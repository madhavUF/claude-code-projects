# PDF Merger

A simple, local web-based tool to combine multiple PDF files with drag-and-drop functionality.

## Features

- Drag and drop PDF files
- Reorder files by dragging them in the list
- Visual preview of files to be merged
- Download merged PDF instantly
- Clean, modern user interface
- Runs locally - no files sent to external servers
- Desktop app that automatically opens in your browser

## Using the Desktop App (macOS)

The easiest way to use PDF Merger is with the desktop application:

1. The app "PDF Merger.app" has been created in the `dist` folder and copied to your Desktop
2. Double-click "PDF Merger.app" on your Desktop to launch the application
3. The app will automatically start the server and open your browser to http://localhost:3000
4. Drag and drop PDF files or click to browse
5. Reorder files by dragging them in the list
6. Click "Merge PDFs" to combine them
7. The merged PDF will be downloaded automatically

**Note:** On first launch, macOS may show a security warning. Go to System Preferences > Security & Privacy and click "Open Anyway".

## Building the Desktop App

To rebuild the desktop application:

```bash
npm run build
```

This will create a new executable in the `dist` folder.

## Development Usage

If you want to run the app from source:

1. Make sure you have Node.js installed
2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the server:
   ```bash
   npm start
   ```

4. Open your browser and navigate to http://localhost:3000

## How It Works

- **Frontend**: HTML, CSS, and vanilla JavaScript for the user interface
- **Backend**: Express.js server to handle file uploads and PDF merging
- **PDF Processing**: pdf-lib library for merging PDF documents

## Privacy

All PDF processing happens locally on your machine. No files are sent to external servers.
