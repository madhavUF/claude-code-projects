const express = require('express');
const multer = require('multer');
const { PDFDocument } = require('pdf-lib');
const fs = require('fs').promises;
const path = require('path');
const { exec } = require('child_process');

const app = express();
const PORT = 3000;

// Determine the correct paths for packaged app
const isPackaged = __dirname.includes('snapshot');
const publicPath = isPackaged
    ? path.join(path.dirname(process.execPath), 'public')
    : path.join(__dirname, 'public');
const uploadsPath = isPackaged
    ? path.join(path.dirname(process.execPath), 'uploads')
    : path.join(__dirname, 'uploads');

console.log('Public path:', publicPath);
console.log('Uploads path:', uploadsPath);

// Configure multer for file uploads
const upload = multer({
    dest: uploadsPath,
    fileFilter: (req, file, cb) => {
        if (file.mimetype === 'application/pdf') {
            cb(null, true);
        } else {
            cb(new Error('Only PDF files are allowed'));
        }
    }
});

// Serve static files
app.use(express.static(publicPath));

// Shutdown endpoint
app.post('/shutdown', (req, res) => {
    console.log('Shutdown request received...');
    res.json({ message: 'Server shutting down' });

    // Give time for response to be sent
    setTimeout(() => {
        console.log('Server shutting down gracefully...');
        process.exit(0);
    }, 500);
});

// Merge PDFs endpoint
app.post('/merge', upload.array('pdfs'), async (req, res) => {
    try {
        if (!req.files || req.files.length < 2) {
            return res.status(400).json({ error: 'At least 2 PDF files are required' });
        }

        console.log(`Merging ${req.files.length} PDFs...`);

        // Create a new PDF document
        const mergedPdf = await PDFDocument.create();

        // Process each uploaded PDF
        for (const file of req.files) {
            const pdfBytes = await fs.readFile(file.path);
            const pdf = await PDFDocument.load(pdfBytes);
            const copiedPages = await mergedPdf.copyPages(pdf, pdf.getPageIndices());
            copiedPages.forEach((page) => {
                mergedPdf.addPage(page);
            });
        }

        // Save the merged PDF
        const mergedPdfBytes = await mergedPdf.save();

        // Clean up uploaded files
        for (const file of req.files) {
            await fs.unlink(file.path).catch(console.error);
        }

        console.log('PDFs merged successfully');

        // Send the merged PDF
        res.setHeader('Content-Type', 'application/pdf');
        res.setHeader('Content-Disposition', 'attachment; filename=merged.pdf');
        res.send(Buffer.from(mergedPdfBytes));

    } catch (error) {
        console.error('Error merging PDFs:', error);

        // Clean up files on error
        if (req.files) {
            for (const file of req.files) {
                await fs.unlink(file.path).catch(console.error);
            }
        }

        res.status(500).json({ error: 'Failed to merge PDFs: ' + error.message });
    }
});

// Create uploads directory if it doesn't exist
async function ensureUploadsDir() {
    try {
        await fs.access(uploadsPath);
    } catch {
        await fs.mkdir(uploadsPath, { recursive: true });
        console.log('Created uploads directory');
    }
}

// Function to open browser
function openBrowser(url) {
    const platform = process.platform;
    let command;

    switch (platform) {
        case 'darwin':
            command = `open ${url}`;
            break;
        case 'win32':
            command = `start ${url}`;
            break;
        default:
            command = `xdg-open ${url}`;
    }

    exec(command, (error) => {
        if (error) {
            console.error('Failed to open browser:', error);
        }
    });
}

// Start server
ensureUploadsDir().then(() => {
    app.listen(PORT, () => {
        console.log(`\n🚀 PDF Merger is running!`);
        console.log(`\n📂 Opening browser at: http://localhost:${PORT}`);
        console.log(`\n   Drag and drop PDF files to merge them.\n`);

        // Open browser automatically after a short delay
        setTimeout(() => {
            openBrowser(`http://localhost:${PORT}`);
        }, 1000);
    });
});
