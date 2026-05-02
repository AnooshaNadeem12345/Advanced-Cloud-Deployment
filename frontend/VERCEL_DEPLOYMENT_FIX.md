# Vercel Deployment Fix - "Failed to fetch" Error

## Root Cause

The "Failed to fetch" error occurs due to **authentication token mismatch** between frontend and backend:

1. **Frontend generates mock session IDs** like `user_1717123456789` (not valid UUIDs)
2. **Backend expects either:**
   - A valid JWT token, OR
   - A properly formatted UUID v4 string
3. When the backend tries to parse `user_1234567890` as a UUID, it fails → 401 Unauthorized → "Failed to fetch"

## Solution Steps

### Step 1: Fix Authentication Token Format (CRITICAL)

The frontend mock auth is generating invalid user IDs. You need to use **proper UUIDs**.

**Option A: Use Real Better Auth** (Recommended for Production)
- Set up Better Auth server properly
- It will generate valid UUID session tokens

**Option B: Fix Mock Auth for Development** (Quick Fix)
- Change the mock session to use valid UUIDs
- Install uuid: `npm install uuid`
- Import: `import { v4 as uuidv4 } from 'uuid';`
- Replace `'user_' + Date.now()` with `uuidv4()`

### Step 2: Configure Environment Variables on Vercel

You need to set these environment variables in your **Vercel dashboard** for the frontend project:

```bash
# Run this in your project root
vercel env add NEXT_PUBLIC_API_URL
# Enter: https://anoosha123-chatbot-integration.hf.space

vercel env add BETTER_AUTH_SECRET
# Use the same value from your .env.local file
```

Or manually add them in Vercel Dashboard:
1. Go to your Vercel project settings
2. Navigate to "Environment Variables"
3. Add these variables:
   - `NEXT_PUBLIC_API_URL` = `https://anoosha123-chatbot-integration.hf.space`
   - `BETTER_AUTH_SECRET` = `f1e56d881ddd5c545f8c92879ad121677e1935f1a8baac889f31f60571d43273`
   - `NEXT_PUBLIC_BETTER_AUTH_URL` = `https://your-frontend-url.vercel.app`

### Step 3: Verify Backend CORS Configuration

Your backend is deployed on HuggingFace with `ENVIRONMENT=development`, which has `allow_origins=["*"]`. This should work, but verify:

1. Check HuggingFace space environment variables
2. Ensure `ENVIRONMENT=development` is set
3. Or better yet, set `FRONTEND_URL` to your Vercel deployment URL

### Step 4: Redeploy Frontend

After fixing the auth and env vars:

```bash
cd frontend
npm run build
vercel --prod
```

## Quick Fix for Immediate Testing

If you want to test immediately, update `auth-client.ts`:

```typescript
// Add this import at the top
import { v4 as uuidv4 } from 'uuid';

// Then in signUp function (line ~106):
const mockSession: UserSession = {
  user: {
    id: uuidv4(),  // ← Changed from 'user_' + Date.now()
    email: credentials.email,
    // ... rest stays the same
  },
  // ...
};

// Same for signIn function (line ~149)
```

Then install the uuid package:
```bash
cd frontend
npm install uuid @types/uuid
```

## Verification Checklist

- [ ] Frontend user ID is a valid UUID v4 format
- [ ] `NEXT_PUBLIC_API_URL` is set in Vercel environment variables
- [ ] Backend CORS allows your Vercel frontend URL
- [ ] Backend is healthy: `https://anoosha123-chatbot-integration.hf.space/health` returns `{"status":"healthy"}`
- [ ] Frontend is redeployed after env var changes

## Testing Locally

Before deploying, test locally:

```bash
cd frontend
npm run dev
# Open http://localhost:3000
# Try to create tasks and use chatbot
# Check browser console for exact error messages
```

If it works locally but not on Vcerel, the issue is definitely environment variables.
