import { useEffect, useRef, useState } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { connect, Room, LocalVideoTrack, RemoteVideoTrack, RemoteAudioTrack } from 'twilio-video';
import { apiClient } from '../api/axios';

export const VideoCall = () => {
  const { appointmentId } = useParams();
  const navigate = useNavigate();
  
  const [room, setRoom] = useState<Room | null>(null);
  const [connecting, setConnecting] = useState(true);
  const [participants, setParticipants] = useState<Map<string, any>>(new Map());
  const [audioEnabled, setAudioEnabled] = useState(true);
  const [videoEnabled, setVideoEnabled] = useState(true);
  const [isScreenSharing, setIsScreenSharing] = useState(false);
  const [screenTrack, setScreenTrack] = useState<any>(null);
  
  const localVideoRef = useRef<HTMLVideoElement>(null);
  const remoteVideosRef = useRef<HTMLDivElement>(null);
  const roomRef = useRef<Room | null>(null);
  const isJoining = useRef(false);

  useEffect(() => {
    if (!appointmentId) {
      alert('No appointment ID provided');
      navigate('/appointments');
      return;
    }

    // Prevent multiple simultaneous join attempts
    if (isJoining.current) {
      return;
    }

    // Get token and connect
    const joinRoom = async () => {
      isJoining.current = true;
      try {
        const response = await apiClient.post('/video/token', {
          appointment_id: parseInt(appointmentId)
        });

        const { token, room_name } = response.data;

        // Connect to Twilio room
        const newRoom = await connect(token, {
          name: room_name,
          audio: true,
          // Request a higher capture resolution to avoid upscaling/pixelation.
          // Twilio will negotiate the best possible resolution, but requesting
          // 1280x720 with 30fps gives a good balance for consumer webcams.
          video: { width: 1280, height: 720, frameRate: 30 }
        });

        roomRef.current = newRoom;
        setRoom(newRoom);
        setConnecting(false);
        isJoining.current = false;

        // Attach local video track to video element
        newRoom.localParticipant.videoTracks.forEach(publication => {
          if (publication.track && localVideoRef.current) {
            publication.track.attach(localVideoRef.current);
          }
        });

        // Handle existing participants
        newRoom.participants.forEach(participantConnected);

        // Handle new participants
        newRoom.on('participantConnected', participantConnected);
        newRoom.on('participantDisconnected', participantDisconnected);

      } catch (error: any) {
        console.error('Error joining room:', error);
        isJoining.current = false;
        setConnecting(false);
        const errorMsg = error.message || error.response?.data?.detail || 'Failed to join video call';
        alert(errorMsg);
        navigate('/appointments');
      }
    };

    joinRoom();

    // Cleanup on unmount
    return () => {
      if (roomRef.current) {
        console.log('Disconnecting from room...');
        roomRef.current.disconnect();
        roomRef.current = null;
      }
      isJoining.current = false;
    };
  }, [appointmentId, navigate]);

  const participantConnected = (participant: any) => {
    const newParticipants = new Map(participants);
    newParticipants.set(participant.sid, participant);
    setParticipants(newParticipants);

    // Attach participant's tracks
    participant.tracks.forEach((publication: any) => {
      if (publication.track) {
        attachTrack(publication.track);
      }
    });

    // Listen for new tracks
    participant.on('trackSubscribed', attachTrack);
  };

  const participantDisconnected = (participant: any) => {
    const newParticipants = new Map(participants);
    newParticipants.delete(participant.sid);
    setParticipants(newParticipants);
  };

  const attachTrack = (track: RemoteVideoTrack | RemoteAudioTrack | LocalVideoTrack) => {
    if (remoteVideosRef.current) {
      const element = track.attach();
      // Ensure video elements play inline on mobile and don't get scaled up
      try {
        if (element instanceof HTMLMediaElement) {
          element.setAttribute('playsinline', 'true');
          element.autoplay = true;
          element.style.width = '100%';
          element.style.height = '100%';
          // Use cover to fill the container while keeping aspect ratio.
          // This prevents visible pixelation caused by upscaling a small source.
          element.style.objectFit = 'cover';
          element.style.maxWidth = '100%';
          element.style.maxHeight = '100%';
        }
      } catch (e) {
        // ignore type differences in some environments
      }
      element.style.backgroundColor = '#0f172a';
      element.className = 'rounded-lg';
      remoteVideosRef.current.appendChild(element);
    }
  };

  const leaveRoom = () => {
    if (roomRef.current) {
      roomRef.current.disconnect();
      roomRef.current = null;
    }
    if (room) {
      room.disconnect();
    }
    navigate('/appointments');
  };

  const toggleAudio = () => {
    const currentRoom = roomRef.current || room;
    if (currentRoom) {
      currentRoom.localParticipant.audioTracks.forEach(publication => {
        if (audioEnabled) {
          publication.track.disable();
        } else {
          publication.track.enable();
        }
      });
      setAudioEnabled(!audioEnabled);
    }
  };

  const toggleVideo = () => {
    const currentRoom = roomRef.current || room;
    if (currentRoom) {
      currentRoom.localParticipant.videoTracks.forEach(publication => {
        if (videoEnabled) {
          publication.track.disable();
        } else {
          publication.track.enable();
        }
      });
      setVideoEnabled(!videoEnabled);
    }
  };

  const startScreenShare = async () => {
    const currentRoom = roomRef.current || room;
    if (!currentRoom) return;

    try {
      // Get screen share stream
      const stream = await navigator.mediaDevices.getDisplayMedia({
        video: {
          width: { ideal: 1920 },
          height: { ideal: 1080 }
        }
      });

      const screenVideoTrack = stream.getVideoTracks()[0];

      // Import LocalVideoTrack dynamically
      const { LocalVideoTrack } = await import('twilio-video');
      const localScreenTrack = new LocalVideoTrack(screenVideoTrack);

      // Stop current video track
      currentRoom.localParticipant.videoTracks.forEach(publication => {
        publication.track.stop();
        publication.unpublish();
      });

      // Publish screen share track
      await currentRoom.localParticipant.publishTrack(localScreenTrack);

      // Attach to local video element
      if (localVideoRef.current) {
        localScreenTrack.attach(localVideoRef.current);
      }

      setScreenTrack(localScreenTrack);
      setIsScreenSharing(true);

      // Handle when user stops sharing via browser UI
      screenVideoTrack.onended = () => {
        stopScreenShare();
      };

    } catch (error) {
      console.error('Error starting screen share:', error);
      alert('Failed to start screen sharing. Please allow screen sharing permissions.');
    }
  };

  const stopScreenShare = async () => {
    const currentRoom = roomRef.current || room;
    if (!currentRoom || !screenTrack) return;

    try {
      // Stop and unpublish screen track
      screenTrack.stop();
      currentRoom.localParticipant.unpublish(screenTrack);

      // Restart camera
      const stream = await navigator.mediaDevices.getUserMedia({
        video: { width: 640, height: 480 }
      });

      const videoTrack = stream.getVideoTracks()[0];
      const { LocalVideoTrack } = await import('twilio-video');
      const localVideoTrack = new LocalVideoTrack(videoTrack);

      // Publish camera track
      await currentRoom.localParticipant.publishTrack(localVideoTrack);

      // Attach to local video element
      if (localVideoRef.current) {
        localVideoTrack.attach(localVideoRef.current);
      }

      setScreenTrack(null);
      setIsScreenSharing(false);
      setVideoEnabled(true);

    } catch (error) {
      console.error('Error stopping screen share:', error);
      alert('Failed to restart camera');
    }
  };

  if (connecting) {
    return (
      <div className="flex items-center justify-center h-screen bg-gray-100 dark:bg-gray-900">
        <div className="text-center">
          <div className="animate-spin rounded-full h-16 w-16 border-b-2 border-blue-600 dark:border-blue-400 mx-auto mb-4"></div>
          <p className="text-lg text-gray-900 dark:text-gray-100">Connecting to video call...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="h-screen bg-gray-900 flex flex-col">
      {/* Header */}
      <div className="bg-gray-800 px-6 py-4 flex items-center justify-between">
        <h1 className="text-white text-xl font-semibold">Video Consultation</h1>
        <button
          onClick={leaveRoom}
          className="bg-red-600 hover:bg-red-700 text-white px-6 py-2 rounded-lg"
        >
          Leave Call
        </button>
      </div>

      {/* Video Grid */}
      <div className="flex-1 p-4 grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Local Video */}
        <div className="relative bg-gray-800 rounded-lg overflow-hidden flex items-center justify-center min-h-96">
          <video
            ref={localVideoRef}
            autoPlay
            muted
            playsInline
            className="w-full h-full object-cover"
          />
          <div className="absolute bottom-4 left-4 bg-black bg-opacity-50 text-white px-3 py-1 rounded text-sm">
            You
          </div>
        </div>

        {/* Remote Videos */}
        <div className="relative bg-gray-800 rounded-lg overflow-hidden flex items-center justify-center min-h-96">
          <div ref={remoteVideosRef} className="w-full h-full flex items-center justify-center" />
          {participants.size === 0 && (
            <div className="absolute inset-0 flex items-center justify-center text-gray-400">
              Waiting for other participant...
            </div>
          )}
        </div>
      </div>

      {/* Controls */}
      <div className="bg-gray-800 px-6 py-4 flex items-center justify-center gap-4">
        <button
          onClick={toggleAudio}
          className={`p-4 rounded-full ${
            audioEnabled ? 'bg-gray-700 hover:bg-gray-600' : 'bg-red-600 hover:bg-red-700'
          } text-white transition-colors`}
          title={audioEnabled ? 'Mute' : 'Unmute'}
        >
          {audioEnabled ? (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M19 11a7 7 0 01-7 7m0 0a7 7 0 01-7-7m7 7v4m0 0H8m4 0h4m-4-8a3 3 0 01-3-3V5a3 3 0 116 0v6a3 3 0 01-3 3z" />
            </svg>
          ) : (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M5.586 15H4a1 1 0 01-1-1v-4a1 1 0 011-1h1.586l4.707-4.707C10.923 3.663 12 4.109 12 5v14c0 .891-1.077 1.337-1.707.707L5.586 15z" />
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M17 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2" />
            </svg>
          )}
        </button>

        <button
          onClick={toggleVideo}
          className={`p-4 rounded-full ${
            videoEnabled ? 'bg-gray-700 hover:bg-gray-600' : 'bg-red-600 hover:bg-red-700'
          } text-white transition-colors`}
          title={videoEnabled ? 'Turn off camera' : 'Turn on camera'}
          disabled={isScreenSharing}
        >
          {videoEnabled ? (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M15 10l4.553-2.276A1 1 0 0121 8.618v6.764a1 1 0 01-1.447.894L15 14M5 18h8a2 2 0 002-2V8a2 2 0 00-2-2H5a2 2 0 00-2 2v8a2 2 0 002 2z" />
            </svg>
          ) : (
            <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" />
            </svg>
          )}
        </button>

        <button
          onClick={isScreenSharing ? stopScreenShare : startScreenShare}
          className={`p-4 rounded-full ${
            isScreenSharing ? 'bg-blue-600 hover:bg-blue-700' : 'bg-gray-700 hover:bg-gray-600'
          } text-white transition-colors`}
          title={isScreenSharing ? 'Stop sharing' : 'Share screen'}
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" />
          </svg>
        </button>

        <button
          onClick={leaveRoom}
          className="p-4 px-8 rounded-full bg-red-600 hover:bg-red-700 text-white transition-colors"
          title="Leave call"
        >
          <svg className="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M16 8l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2M5 3a2 2 0 00-2 2v1c0 8.284 6.716 15 15 15h1a2 2 0 002-2v-3.28a1 1 0 00-.684-.948l-4.493-1.498a1 1 0 00-1.21.502l-1.13 2.257a11.042 11.042 0 01-5.516-5.517l2.257-1.128a1 1 0 00.502-1.21L9.228 3.683A1 1 0 008.279 3H5z" />
          </svg>
        </button>
      </div>

      {/* Participants Info */}
      <div className="bg-gray-800 px-6 py-3 text-white text-sm">
        {participants.size} participant{participants.size !== 1 ? 's' : ''} in call
      </div>
    </div>
  );
}
