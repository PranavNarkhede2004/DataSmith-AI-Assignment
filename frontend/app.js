const fileInput = document.getElementById('fileInput');
const dropzone = document.getElementById('dropzone');
const fileList = document.getElementById('fileList');
const sendBtn = document.getElementById('sendBtn');
const queryInput = document.getElementById('queryInput');
const resultsArea = document.getElementById('resultsArea');
const sendIcon = document.getElementById('sendIcon');
const loadingIcon = document.getElementById('loadingIcon');

let selectedFiles = [];

// File Selection Handling
dropzone.addEventListener('click', () => fileInput.click());

dropzone.addEventListener('dragover', (e) => {
    e.preventDefault();
    dropzone.classList.add('border-blue-500', 'bg-gray-800');
});

dropzone.addEventListener('dragleave', () => {
    dropzone.classList.remove('border-blue-500', 'bg-gray-800');
});

dropzone.addEventListener('drop', (e) => {
    e.preventDefault();
    dropzone.classList.remove('border-blue-500', 'bg-gray-800');
    if (e.dataTransfer.files.length) {
        addFiles(Array.from(e.dataTransfer.files));
    }
});

fileInput.addEventListener('change', () => {
    if (fileInput.files.length) {
        addFiles(Array.from(fileInput.files));
    }
});

function addFiles(files) {
    selectedFiles = [...selectedFiles, ...files];
    updateFileList();
}

function removeFile(index) {
    selectedFiles.splice(index, 1);
    updateFileList();
}

function updateFileList() {
    fileList.innerHTML = '';
    selectedFiles.forEach((file, index) => {
        const badge = document.createElement('div');
        badge.className = 'bg-gray-700 text-sm px-3 py-1 rounded-full flex items-center gap-2 border border-gray-600';
        badge.innerHTML = `
            <span class="truncate max-w-[150px]" title="${file.name}">${file.name}</span>
            <button onclick="removeFile(${index})" class="text-red-400 hover:text-red-300 focus:outline-none">&times;</button>
        `;
        fileList.appendChild(badge);
    });
}

// Form Submission
sendBtn.addEventListener('click', async () => {
    const query = queryInput.value.trim();
    if (!query && selectedFiles.length === 0) {
        alert("Please provide a query or select files.");
        return;
    }

    setLoading(true);

    const formData = new FormData();
    formData.append('query', query);
    selectedFiles.forEach(f => formData.append('files', f));

    try {
        const response = await fetch('http://localhost:8000/chat', {
            method: 'POST',
            body: formData
        });

        if (!response.ok) {
            let errMsg = response.statusText;
            try {
                const errData = await response.json();
                if (errData.detail) errMsg = errData.detail;
            } catch(e) {}
            throw new Error(errMsg);
        }
        
        const data = await response.json();
        renderResults(data, query);

        // Clear inputs on success
        queryInput.value = '';
        selectedFiles = [];
        updateFileList();

    } catch (err) {
        renderError(err.message);
    } finally {
        setLoading(false);
    }
});

function setLoading(isLoading) {
    sendBtn.disabled = isLoading;
    queryInput.disabled = isLoading;
    if (isLoading) {
        sendBtn.classList.replace('bg-blue-600', 'bg-gray-600');
        sendIcon.classList.add('hidden');
        loadingIcon.classList.remove('hidden');
    } else {
        sendBtn.classList.replace('bg-gray-600', 'bg-blue-600');
        sendIcon.classList.remove('hidden');
        loadingIcon.classList.add('hidden');
    }
}

// Rendering UI
function renderResults(data, query) {
    resultsArea.innerHTML = ''; // clear previous

    // User Query Bubble
    const queryBubble = document.createElement('div');
    queryBubble.className = 'self-end bg-blue-600 text-white p-4 rounded-t-xl rounded-bl-xl max-w-[80%] animate-fade-in shadow-md';
    queryBubble.innerHTML = `<p class="font-medium">${query || "<em>[No text query provided]</em>"}</p>`;
    resultsArea.appendChild(queryBubble);

    // Agent Response Container
    const agentContainer = document.createElement('div');
    agentContainer.className = 'self-start w-full bg-gray-800 border border-gray-700 p-5 rounded-t-xl rounded-br-xl shadow-lg animate-fade-in';
    
    let html = ``;

    // Clarification logic
    if (data.clarification_needed) {
        html += `<div class="bg-yellow-900/30 border border-yellow-700/50 text-yellow-200 p-4 rounded-lg mb-4">
            <strong>Ambiguity Detected:</strong><br/>
            ${data.clarification_needed}
        </div>`;
    } else {
        // Extracted Content (Collapsible)
        if (Object.keys(data.extracted_content).length > 0) {
            html += `<details class="mb-4 group bg-gray-900/50 rounded-lg border border-gray-700 overflow-hidden">
                <summary class="cursor-pointer p-3 font-semibold text-gray-300 hover:bg-gray-700/50 transition-colors list-none flex justify-between items-center">
                    Extracted Content (${Object.keys(data.extracted_content).length} files)
                    <span class="group-open:rotate-180 transition-transform">&#9660;</span>
                </summary>
                <div class="p-3 border-t border-gray-700 text-sm text-gray-400 space-y-3">`;
            
            for (const [fname, text] of Object.entries(data.extracted_content)) {
                const preview = text.length > 200 ? text.substring(0, 200) + '...' : text;
                html += `<div><strong class="text-gray-300">${fname}:</strong> <span class="whitespace-pre-wrap">${preview}</span></div>`;
            }
            html += `</div></details>`;
        }

        // Plan Trace
        if (data.plan_trace && data.plan_trace.length > 0) {
            html += `<div class="mb-4">
                <h3 class="text-xs font-bold text-gray-500 uppercase mb-2">Agent Plan</h3>
                <div class="flex flex-wrap gap-2 text-sm text-gray-300">
                    <span class="bg-blue-900/30 border border-blue-800 px-3 py-1 rounded text-blue-300 font-mono">${data.plan_trace[0]}</span>
                </div>
            </div>`;
        }

        // Tool Steps
        if (data.tool_steps && data.tool_steps.length > 0) {
            html += `<div class="mb-5 border-l-2 border-gray-600 pl-4 space-y-3">`;
            data.tool_steps.forEach((step, idx) => {
                html += `
                <div>
                    <div class="text-sm font-semibold text-purple-400 font-mono flex items-center gap-2">
                        <span class="w-5 h-5 rounded-full bg-purple-900 text-xs flex items-center justify-center">${idx + 1}</span>
                        ${step.tool}
                        <span class="text-xs text-gray-500 bg-gray-800 px-2 py-0.5 rounded border border-gray-700">${step.duration_ms} ms</span>
                    </div>
                </div>`;
            });
            html += `</div>`;
        }

        // Final Result
        html += `<div>
            <h3 class="text-xs font-bold text-gray-500 uppercase mb-2">Final Output</h3>
            <div class="prose prose-invert max-w-none text-gray-100 bg-gray-900 p-4 rounded-lg border border-gray-700 shadow-inner">
                <pre class="font-sans text-sm">${typeof data.final_result === 'string' ? data.final_result : JSON.stringify(data.final_result, null, 2)}</pre>
            </div>
        </div>`;
        
        // Cost Estimate
        if (data.estimated_cost_usd !== undefined) {
            html += `<div class="mt-4 text-xs text-green-400/70 font-mono text-right">
                Estimated Compute Cost: $${data.estimated_cost_usd.toFixed(4)}
            </div>`;
        }
    }

    agentContainer.innerHTML = html;
    resultsArea.appendChild(agentContainer);
    window.scrollTo({ top: document.body.scrollHeight, behavior: 'smooth' });
}

function renderError(msg) {
    const errorDiv = document.createElement('div');
    errorDiv.className = 'w-full bg-red-900/30 border border-red-700 text-red-200 p-4 rounded-lg shadow animate-fade-in';
    errorDiv.innerHTML = `<strong>Error executing request:</strong> ${msg}`;
    resultsArea.appendChild(errorDiv);
}
