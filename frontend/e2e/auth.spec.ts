import { test, expect } from '@playwright/test'

test.describe('Authentication Flow', () => {
  test('should login successfully', async ({ page }) => {
    await page.goto('http://localhost:5173/login')
    
    await page.fill('input[name="email"]', 'test@example.com')
    await page.fill('input[name="password"]', 'password123')
    await page.click('button[type="submit"]')
    
    await expect(page).toHaveURL(/dashboard/)
  })

  test('should register new user', async ({ page }) => {
    await page.goto('http://localhost:5173/register')
    
    await page.fill('input[type="email"]', 'newuser@example.com')
    await page.fill('input[type="password"]', 'password123')
    await page.selectOption('select', 'patient')
    await page.click('button[type="submit"]')
    
    await expect(page).toHaveURL(/login/)
  })
})

test.describe('Doctor Search', () => {
  test('should search for doctors', async ({ page }) => {
    // Login first
    await page.goto('http://localhost:5173/login')
    await page.fill('input[name="email"]', 'patient@example.com')
    await page.fill('input[name="password"]', 'password123')
    await page.click('button[type="submit"]')
    
    await page.goto('http://localhost:5173/search-doctors')
    await expect(page.locator('h1')).toContainText('Find a Doctor')
  })
})
