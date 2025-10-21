let pdfFiles = [];
let draggedIndex = null;

const dropZone = document.getElementById('dropZone');
const fileInput = document.getElementById('fileInput');
const fileListContainer = document.getElementById('fileListContainer');
const mergeBtn = document.getElementById('mergeBtn');
const statusMessage = document.getElementById('statusMessage');

// Handle window/tab close - shutdown server
window.addEventListener('beforeunload', (e) => {
    // Send shutdown request with sendBeacon for reliability
    // This fires when the window/tab is actually closing
    fetch('/shutdown', {
        method: 'POST',
        keepalive: true
    }).catch(() => {
        // Fallback to sendBeacon if fetch fails
        navigator.sendBeacon('/shutdown');
    });
});

// Drop zone click handler
dropZone.addEventListener('click', () => {
    fileInput.click();
});

// File input change handler
fileInput.addEventListener('change', (e) => {
    handleFiles(e.target.files);
    fileInput.value = ''; // Reset input
});

// Drag and drop handlers for drop zone
dropZone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropZone.classList.add('drag-over');
});

dropZone.addEventListener('dragleave', () => {
    dropZone.classList.remove('drag-over');
});

dropZone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropZone.classList.remove('drag-over');
    handleFiles(e.dataTransfer.files);
});

// Handle files
function handleFiles(files) {
    const pdfFilesArray = Array.from(files).filter(file => file.type === 'application/pdf');

    if (pdfFilesArray.length === 0) {
        showStatus('Please select PDF files only', 'error');
        return;
    }

    pdfFiles.push(...pdfFilesArray);
    renderFileList();
    updateMergeButton();
    showStatus(`Added ${pdfFilesArray.length} file(s)`, 'success');
}

// Render file list
function renderFileList() {
    if (pdfFiles.length === 0) {
        fileListContainer.innerHTML = '<div class="empty-state">No files added yet</div>';
        return;
    }

    fileListContainer.innerHTML = pdfFiles.map((file, index) => `
        <div class="file-item" draggable="true" data-index="${index}">
            <div class="file-info">
                <div class="file-icon">PDF</div>
                <div>
                    <div class="file-name">${file.name}</div>
                    <span class="file-size">${formatFileSize(file.size)}</span>
                </div>
            </div>
            <div class="file-actions">
                <button class="btn btn-remove" onclick="removeFile(${index})">Remove</button>
            </div>
        </div>
    `).join('');

    // Add drag and drop handlers for reordering
    const fileItems = fileListContainer.querySelectorAll('.file-item');
    fileItems.forEach(item => {
        item.addEventListener('dragstart', handleDragStart);
        item.addEventListener('dragover', handleDragOver);
        item.addEventListener('drop', handleDrop);
        item.addEventListener('dragend', handleDragEnd);
    });
}

// Format file size
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// Remove file
function removeFile(index) {
    pdfFiles.splice(index, 1);
    renderFileList();
    updateMergeButton();
    showStatus('File removed', 'info');
}

// Drag and drop for reordering
function handleDragStart(e) {
    draggedIndex = parseInt(e.target.getAttribute('data-index'));
    e.target.classList.add('dragging');
}

function handleDragOver(e) {
    e.preventDefault();
}

function handleDrop(e) {
    e.preventDefault();
    const dropIndex = parseInt(e.target.closest('.file-item').getAttribute('data-index'));

    if (draggedIndex !== dropIndex) {
        const draggedFile = pdfFiles[draggedIndex];
        pdfFiles.splice(draggedIndex, 1);
        pdfFiles.splice(dropIndex, 0, draggedFile);
        renderFileList();
        showStatus('Files reordered', 'info');
    }
}

function handleDragEnd(e) {
    e.target.classList.remove('dragging');
    draggedIndex = null;
}

// Update merge button state
function updateMergeButton() {
    mergeBtn.disabled = pdfFiles.length < 2;
}

// Show status message
function showStatus(message, type) {
    statusMessage.textContent = message;
    statusMessage.className = `status-message status-${type}`;
    statusMessage.classList.remove('hidden');

    setTimeout(() => {
        statusMessage.classList.add('hidden');
    }, 3000);
}

// Merge PDFs
mergeBtn.addEventListener('click', async () => {
    if (pdfFiles.length < 2) {
        showStatus('Please add at least 2 PDF files', 'error');
        return;
    }

    mergeBtn.disabled = true;
    mergeBtn.textContent = 'Merging...';

    try {
        const formData = new FormData();
        pdfFiles.forEach((file, index) => {
            formData.append('pdfs', file);
        });

        const response = await fetch('/merge', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            throw new Error('Failed to merge PDFs');
        }

        const blob = await response.blob();
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'merged.pdf';
        document.body.appendChild(a);
        a.click();
        window.URL.revokeObjectURL(url);
        document.body.removeChild(a);

        showStatus('PDFs merged successfully!', 'success');

        // Clear files after successful merge
        pdfFiles = [];
        renderFileList();
        updateMergeButton();
    } catch (error) {
        showStatus('Error merging PDFs: ' + error.message, 'error');
        console.error('Error:', error);
    } finally {
        mergeBtn.disabled = false;
        mergeBtn.textContent = 'Merge PDFs';
    }
});
