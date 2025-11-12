# YouTube API Setup Guide

This guide will help you set up YouTube Data API v3 access for automated video uploads.

## Step 1: Create a Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click **"Create Project"** or select an existing project
3. Give it a name like "Indian History YouTube Automation"
4. Click **"Create"**

## Step 2: Enable YouTube Data API v3

1. In your project, go to **"APIs & Services" → "Library"**
2. Search for **"YouTube Data API v3"**
3. Click on it and press **"Enable"**

## Step 3: Configure OAuth Consent Screen

1. Go to **"APIs & Services" → "OAuth consent screen"**
2. Choose **"External"** (unless you have a Google Workspace account)
3. Click **"Create"**
4. Fill in the required fields:
   - **App name**: Indian History YouTube Automation
   - **User support email**: Your email
   - **Developer contact email**: Your email
5. Click **"Save and Continue"**
6. On the **Scopes** page, click **"Add or Remove Scopes"**
7. Search for and add: `https://www.googleapis.com/auth/youtube.upload`
8. Click **"Save and Continue"**
9. On **Test users**, add your YouTube channel's email
10. Click **"Save and Continue"**

## Step 4: Create OAuth 2.0 Credentials

1. Go to **"APIs & Services" → "Credentials"**
2. Click **"+ Create Credentials" → "OAuth client ID"**
3. Choose **"Desktop app"** as Application type
4. Give it a name like "YouTube Uploader"
5. Click **"Create"**
6. Click **"Download JSON"** on the popup (or download from credentials list)
7. **IMPORTANT**: Rename the downloaded file to `client_secrets.json`
8. Move `client_secrets.json` to your project root directory:
   ```
   /Users/madhavayyagari/indian-history-youtube-automation/client_secrets.json
   ```

## Step 5: Important Security Notes

⚠️ **NEVER commit `client_secrets.json` to version control!**

The `.gitignore` file should already exclude:
- `client_secrets.json`
- `token.pickle`

## Step 6: Test Authentication

Once you've placed `client_secrets.json` in the project root, run:

```bash
python main.py authenticate-youtube
```

This will:
1. Open a browser window
2. Ask you to log in to your YouTube account
3. Request permission to upload videos
4. Save authentication token for future uploads

## Step 7: Upload Your First Video

After authentication, you can upload videos:

```bash
# Upload the most recent video
python main.py upload-video

# Upload a specific video
python main.py upload-video --video-path /path/to/video.mp4
```

## Troubleshooting

### "Client secrets file not found"
- Make sure `client_secrets.json` is in the project root directory
- Check the filename is exactly `client_secrets.json`

### "Access blocked: This app's request is invalid"
- Make sure you completed the OAuth consent screen setup
- Add your email to test users
- Wait a few minutes for changes to propagate

### "The request cannot be completed because you have exceeded your quota"
- YouTube API has daily upload quotas
- Free tier: ~6 videos per day
- Quota resets at midnight Pacific Time

### "Invalid grant" or token errors
- Delete `token.pickle` file
- Run `python main.py authenticate-youtube` again

## YouTube API Quota Information

- **Daily quota**: 10,000 units
- **Video upload**: ~1,600 units per upload
- **Free uploads per day**: ~6 videos

For higher quotas, you can apply for quota increase in Google Cloud Console.

## Additional Resources

- [YouTube Data API v3 Documentation](https://developers.google.com/youtube/v3)
- [Google Cloud Console](https://console.cloud.google.com/)
- [YouTube API Quota Calculator](https://developers.google.com/youtube/v3/determine_quota_cost)
