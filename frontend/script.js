// API Configuration
const API_BASE_URL = "http://127.0.0.1:8000";

// Global state
let batchTransactions = [];
let currentGraphData = null;

// DOM Elements
const elements = {
	// Status
	apiStatus: document.getElementById("api-status"),
	statusText: document.getElementById("status-text"),

	// Navigation
	tabBtns: document.querySelectorAll(".tab-btn"),
	tabContents: document.querySelectorAll(".tab-content"),

	// Single transaction
	singleForm: document.getElementById("single-transaction-form"),
	loadSampleBtn: document.getElementById("load-sample"),
	singleResult: document.getElementById("single-result"),

	// Batch transactions
	addTransactionBtn: document.getElementById("add-transaction"),
	clearBatchBtn: document.getElementById("clear-batch"),
	analyzeBatchBtn: document.getElementById("analyze-batch"),
	batchTransactions: document.getElementById("batch-transactions"),
	batchResult: document.getElementById("batch-result"),

	// CSV upload
	csvUploadArea: document.getElementById("csv-upload-area"),
	csvFile: document.getElementById("csv-file"),
	csvResult: document.getElementById("csv-result"),

	// Graph
	graphContainer: document.getElementById("graph-container"),
	sigmaContainer: document.getElementById("sigma-container"),
	graphPlaceholder: document.getElementById("graph-placeholder"),
	graphStats: document.getElementById("graph-stats"),
	resetCameraBtn: document.getElementById("reset-camera"),
	toggleLabelsBtn: document.getElementById("toggle-labels"),

	// Loading
	loadingOverlay: document.getElementById("loading-overlay"),
};

// Graph state
let sigmaInstance = null;
let graphInstance = null;
let showLabels = true;

// Initialize the application
document.addEventListener("DOMContentLoaded", function () {
	initializeApp();
});

async function initializeApp() {
	setupEventListeners();
	await checkAPIStatus();
}

// Event Listeners Setup
function setupEventListeners() {
	// Navigation tabs
	elements.tabBtns.forEach((btn) => {
		btn.addEventListener("click", () => switchTab(btn.dataset.tab));
	});

	// Single transaction form
	elements.singleForm.addEventListener("submit", handleSingleTransaction);
	elements.loadSampleBtn.addEventListener("click", loadSampleData);

	// Batch transaction controls
	elements.addTransactionBtn.addEventListener("click", addTransactionToBatch);
	elements.clearBatchBtn.addEventListener("click", clearBatch);
	elements.analyzeBatchBtn.addEventListener("click", analyzeBatch);

	// CSV upload
	elements.csvFile.addEventListener("change", (e) => {
		console.log("File input change event triggered");
		console.log("Files:", e.target.files);
		handleCSVUpload();
	});
	setupDragAndDrop();

	// Graph controls
	if (elements.resetCameraBtn) {
		elements.resetCameraBtn.addEventListener("click", resetGraphCamera);
	}
	if (elements.toggleLabelsBtn) {
		elements.toggleLabelsBtn.addEventListener("click", toggleGraphLabels);
	}
}

// API Status Check
async function checkAPIStatus() {
	try {
		const response = await fetch(`${API_BASE_URL}/health`);
		const data = await response.json();

		if (response.ok && data.status === "healthy") {
			elements.apiStatus.className = "status-dot online";
			elements.statusText.textContent = "API Online";
		} else {
			throw new Error("API not healthy");
		}
	} catch (error) {
		elements.apiStatus.className = "status-dot offline";
		elements.statusText.textContent = "API Offline";
		console.error("API Status Error:", error);
	}
}

// Tab Navigation
function switchTab(tabName) {
	// Update tab buttons
	elements.tabBtns.forEach((btn) => {
		btn.classList.toggle("active", btn.dataset.tab === tabName);
	});

	// Update tab contents
	elements.tabContents.forEach((content) => {
		content.classList.toggle("active", content.id === `${tabName}-tab`);
	});

	// If Graph View tab is selected, show demo graph
	if (tabName === "graph") {
		showDemoGraph();
	}
}

// Demo graph generator
function showDemoGraph() {
	// Generate 500 nodes
	const nodes = [];
	for (let i = 0; i < 500; i++) {
		nodes.push({
			id: `A${i}`,
			risk_score: Math.random(),
		});
	}
	// Generate random edges
	const edges = [];
	for (let i = 0; i < 1000; i++) {
		const source = `A${Math.floor(Math.random() * 500)}`;
		const target = `A${Math.floor(Math.random() * 500)}`;
		if (source !== target) {
			edges.push({
				source,
				target,
				prediction: Math.random() > 0.95 ? "suspicious" : "normal",
				amount: Math.floor(Math.random() * 10000),
				anomaly_score: Math.random(),
				explanation: "Demo edge",
				id: `E${i}`,
			});
		}
	}
	// Fake result object
	const demoData = { nodes, edges };
	updateGraphVisualization(demoData);
}
// Single Transaction Handling
async function handleSingleTransaction(event) {
	event.preventDefault();

	const formData = new FormData(elements.singleForm);
	const transaction = Object.fromEntries(formData.entries());

	// Convert numeric fields
	transaction["From Bank"] = parseInt(transaction["From Bank"]);
	transaction["To Bank"] = parseInt(transaction["To Bank"]);
	transaction["Amount Received"] = parseFloat(transaction["Amount Received"]);

	showLoading(true);

	try {
		const response = await fetch(`${API_BASE_URL}/predict/single`, {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
			},
			body: JSON.stringify(transaction),
		});

		const result = await response.json();

		if (response.ok) {
			displaySingleResult(result);
		} else {
			throw new Error(result.detail || "Prediction failed");
		}
	} catch (error) {
		displayError(elements.singleResult, error.message);
	} finally {
		showLoading(false);
	}
}

async function loadSampleData() {
	try {
		const response = await fetch(`${API_BASE_URL}/sample-data`);
		const data = await response.json();

		if (response.ok) {
			const sampleData = data.data;

			// Fill form with sample data
			document.getElementById("from-bank").value = sampleData["From Bank"];
			document.getElementById("account").value = sampleData["Account"];
			document.getElementById("to-bank").value = sampleData["To Bank"];
			document.getElementById("account-1").value = sampleData["Account.1"];
			document.getElementById("amount").value = sampleData["Amount Received"];
			document.getElementById("currency").value =
				sampleData["Receiving Currency"];
			document.getElementById("payment-format").value =
				sampleData["Payment Format"];
		}
	} catch (error) {
		console.error("Error loading sample data:", error);
	}
}

function displaySingleResult(result) {
	const resultClass =
		result.prediction === "suspicious" ? "result-danger" : "result-success";
	const icon =
		result.prediction === "suspicious"
			? "fas fa-exclamation-triangle"
			: "fas fa-check-circle";

	elements.singleResult.innerHTML = `
        <div class="result-header">
            <i class="${icon}"></i>
            <span>Transaction ${result.prediction.toUpperCase()}</span>
        </div>
        <div class="result-details">
            <div class="result-item">
                <strong>Transaction ID:</strong>
                ${result.transaction_id}
            </div>
            <div class="result-item">
                <strong>Sender:</strong>
                ${result.sender}
            </div>
            <div class="result-item">
                <strong>Receiver:</strong>
                ${result.receiver}
            </div>
            <div class="result-item">
                <strong>Amount:</strong>
                $${result.amount.toLocaleString()}
            </div>
            <div class="result-item">
                <strong>Anomaly Score:</strong>
                ${(result.anomaly_score * 100).toFixed(1)}%
            </div>
        </div>
    `;

	elements.singleResult.className = `result-container ${resultClass} show`;
}

// Batch Transaction Handling
function addTransactionToBatch() {
	const formData = new FormData(elements.singleForm);
	const transaction = Object.fromEntries(formData.entries());

	// Validate form
	if (!elements.singleForm.checkValidity()) {
		elements.singleForm.reportValidity();
		return;
	}

	// Convert numeric fields
	transaction["From Bank"] = parseInt(transaction["From Bank"]);
	transaction["To Bank"] = parseInt(transaction["To Bank"]);
	transaction["Amount Received"] = parseFloat(transaction["Amount Received"]);

	batchTransactions.push(transaction);
	updateBatchDisplay();

	// Clear form
	elements.singleForm.reset();
}

function updateBatchDisplay() {
	if (batchTransactions.length === 0) {
		elements.batchTransactions.innerHTML =
			'<p style="text-align: center; color: #6c757d;">No transactions added yet</p>';
		return;
	}

	elements.batchTransactions.innerHTML = batchTransactions
		.map(
			(transaction, index) => `
        <div class="batch-item">
            <div class="batch-item-content">
                <strong>${transaction["Account"]} → ${
				transaction["Account.1"]
			}</strong><br>
                <small>$${transaction["Amount Received"].toLocaleString()} ${
				transaction["Receiving Currency"]
			} via ${transaction["Payment Format"]}</small>
            </div>
            <div class="batch-item-actions">
                <button class="btn btn-outline btn-small" onclick="removeBatchTransaction(${index})">
                    <i class="fas fa-trash"></i>
                </button>
            </div>
        </div>
    `
		)
		.join("");
}

function removeBatchTransaction(index) {
	batchTransactions.splice(index, 1);
	updateBatchDisplay();
}

function clearBatch() {
	batchTransactions = [];
	updateBatchDisplay();
	elements.batchResult.classList.remove("show");
}

async function analyzeBatch() {
	if (batchTransactions.length === 0) {
		alert("Please add at least one transaction to analyze");
		return;
	}

	showLoadingWithProgress(true, "Analyzing batch transactions...");

	try {
		updateProgress(25, "Preparing batch data...", "validate");

		const response = await fetch(`${API_BASE_URL}/detect`, {
			method: "POST",
			headers: {
				"Content-Type": "application/json",
			},
			body: JSON.stringify({ transactions: batchTransactions }),
		});

		updateProgress(75, "Running ML analysis...", "analyze");

		const result = await response.json();

		if (response.ok) {
			currentGraphData = result;
			displayBatchResult(result);
			updateGraphVisualization(result);

			updateProgress(100, "Batch analysis complete!", "complete");
			setTimeout(() => showLoadingWithProgress(false), 1000);
		} else {
			throw new Error(result.detail || "Batch analysis failed");
		}
	} catch (error) {
		displayError(elements.batchResult, error.message);
		showLoadingWithProgress(false);
	}
}

function displayBatchResult(result) {
	const suspiciousCount = result.edges.filter(
		(edge) => edge.prediction === "suspicious"
	).length;
	const normalCount = result.edges.filter(
		(edge) => edge.prediction === "normal"
	).length;
	const totalTransactions = result.edges.length;

	elements.batchResult.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <h3>${totalTransactions}</h3>
                <p>Total Transactions</p>
            </div>
            <div class="stat-card">
                <h3>${suspiciousCount}</h3>
                <p>Suspicious</p>
            </div>
            <div class="stat-card">
                <h3>${normalCount}</h3>
                <p>Normal</p>
            </div>
            <div class="stat-card">
                <h3>${result.nodes.length}</h3>
                <p>Accounts</p>
            </div>
        </div>
        <div class="result-header">
            <i class="fas fa-chart-line"></i>
            <span>Batch Analysis Complete</span>
        </div>
        <p>Analysis complete! Switch to the Graph View tab to see the transaction network visualization.</p>
    `;

	elements.batchResult.className = "result-container result-success show";
}

// CSV Upload Handling
function setupDragAndDrop() {
	console.log("Setting up drag and drop functionality");

	elements.csvUploadArea.addEventListener("dragover", (e) => {
		e.preventDefault();
		elements.csvUploadArea.classList.add("dragover");
	});

	elements.csvUploadArea.addEventListener("dragleave", () => {
		elements.csvUploadArea.classList.remove("dragover");
	});

	elements.csvUploadArea.addEventListener("drop", (e) => {
		e.preventDefault();
		elements.csvUploadArea.classList.remove("dragover");
		console.log("File dropped");

		const files = e.dataTransfer.files;
		console.log("Dropped files:", files);

		if (files.length > 0 && files[0].name.endsWith(".csv")) {
			console.log("Valid CSV file dropped:", files[0].name);
			// Create a new DataTransfer object to properly set the files
			const dt = new DataTransfer();
			dt.items.add(files[0]);
			elements.csvFile.files = dt.files;
			handleCSVUpload();
		} else {
			console.log("Invalid file or no CSV file dropped");
			alert("Please drop a valid CSV file");
		}
	});

	// Also add click functionality to the upload area
	elements.csvUploadArea.addEventListener("click", (e) => {
		// Don't trigger if clicking the button
		if (e.target.tagName !== "BUTTON") {
			console.log("Upload area clicked");
			elements.csvFile.click();
		}
	});
}

async function handleCSVUpload() {
	console.log("handleCSVUpload called");
	const file = elements.csvFile.files[0];
	console.log("Selected file:", file);

	if (!file) {
		console.log("No file selected");
		return;
	}

	if (!file.name.endsWith(".csv")) {
		alert("Please select a CSV file");
		return;
	}

	console.log("Starting CSV upload for file:", file.name);
	showLoadingWithProgress(true, "Uploading CSV file...");

	try {
		// Step 1: Upload file
		updateProgress(20, "Uploading file...", "upload");
		console.log("Creating FormData...");

		const formData = new FormData();
		formData.append("file", file);
		console.log("FormData created, making API request...");

		// Step 2: Validate data
		updateProgress(40, "Validating data format...", "validate");

		const response = await fetch(`${API_BASE_URL}/predict/csv`, {
			method: "POST",
			body: formData,
		});

		console.log("API response status:", response.status);

		// Step 3: Process transactions
		updateProgress(70, "Processing transactions...", "process");

		const result = await response.json();
		console.log("API response result:", result);

		if (response.ok) {
			// Step 4: Analyze with ML
			updateProgress(90, "Running ML analysis...", "analyze");

			currentGraphData = result;
			displayCSVResult(result);
			updateGraphVisualization(result);

			// Complete
			updateProgress(100, "Analysis complete!", "complete");
			setTimeout(() => showLoadingWithProgress(false), 1000);
		} else {
			throw new Error(result.detail || "CSV processing failed");
		}
	} catch (error) {
		console.error("CSV upload error:", error);
		displayError(elements.csvResult, error.message);
		showLoadingWithProgress(false);
	}
}

function displayCSVResult(result) {
	const suspiciousCount = result.edges.filter(
		(edge) => edge.prediction === "suspicious"
	).length;
	const normalCount = result.edges.filter(
		(edge) => edge.prediction === "normal"
	).length;
	const totalTransactions = result.edges.length;

	elements.csvResult.innerHTML = `
        <div class="stats-grid">
            <div class="stat-card">
                <h3>${totalTransactions}</h3>
                <p>Total Transactions</p>
            </div>
            <div class="stat-card">
                <h3>${suspiciousCount}</h3>
                <p>Suspicious</p>
            </div>
            <div class="stat-card">
                <h3>${normalCount}</h3>
                <p>Normal</p>
            </div>
            <div class="stat-card">
                <h3>${result.nodes.length}</h3>
                <p>Accounts</p>
            </div>
        </div>
        <div class="result-header">
            <i class="fas fa-file-csv"></i>
            <span>CSV Analysis Complete</span>
        </div>
        <p>CSV file processed successfully! Switch to the Graph View tab to see the transaction network visualization.</p>
    `;

	elements.csvResult.className = "result-container result-success show";
}

// Graph Visualization with Sigma.js
function updateGraphVisualization(data) {
	if (!data || !data.nodes || !data.edges) {
		return;
	}

	console.log("Updating graph visualization with data:", data);

	// Hide placeholder and show sigma container
	elements.graphPlaceholder.style.display = "none";
	elements.sigmaContainer.style.display = "block";

	// Update graph stats
	const suspiciousCount = data.edges.filter(
		(edge) => edge.prediction === "suspicious"
	).length;
	elements.graphStats.textContent = `${data.nodes.length} accounts, ${data.edges.length} transactions (${suspiciousCount} suspicious)`;

	// Create or update the graph
	createSigmaGraph(data);
}

function createSigmaGraph(data) {
	// Clear existing graph
	if (sigmaInstance) {
		sigmaInstance.kill();
		sigmaInstance = null;
	}

	// Create new multi-graph instance
	graphInstance = new graphology.Graph({ multi: true });

	// Add nodes (accounts)
	data.nodes.forEach((node) => {
		const riskLevel =
			node.risk_score > 0.7 ? "high" : node.risk_score > 0.4 ? "medium" : "low";
		const nodeColor =
			node.risk_score > 0.7
				? "#e74c3c"
				: node.risk_score > 0.4
				? "#f39c12"
				: "#3498db";
		const nodeSize = Math.max(8, Math.min(20, 8 + node.risk_score * 12));

		graphInstance.addNode(node.id, {
			x: Math.random() * 100,
			y: Math.random() * 100,
			size: nodeSize,
			color: nodeColor,
			label: node.id,
			risk_score: node.risk_score,
			risk_level: riskLevel,
		});
	});

	// Add edges (transactions)
	data.edges.forEach((edge) => {
		const edgeColor = edge.prediction === "suspicious" ? "#e74c3c" : "#27ae60";
		const edgeSize = edge.prediction === "suspicious" ? 3 : 1;

		try {
			graphInstance.addEdge(edge.source, edge.target, {
				color: edgeColor,
				size: edgeSize,
				type: "arrow",
				prediction: edge.prediction,
				amount: edge.amount,
				anomaly_score: edge.anomaly_score,
				explanation: edge.explanation,
				transaction_id: edge.id,
			});
		} catch (error) {
			// Should not happen with multi: true
			console.warn("Could not add edge:", edge, error);
		}
	});

	// Apply force-directed layout
	applyForceLayout(graphInstance);

	// Create Sigma instance
	sigmaInstance = new Sigma(graphInstance, elements.sigmaContainer, {
		renderLabels: showLabels,
		defaultNodeColor: "#3498db",
		defaultEdgeColor: "#bdc3c7",
		labelFont: "Arial",
		labelSize: 12,
		labelWeight: "bold",
		edgeLabelFont: "Arial",
		edgeLabelSize: 10,
	});

	// Add click handlers
	sigmaInstance.on("clickNode", (event) => {
		const nodeId = event.node;
		const nodeData = graphInstance.getNodeAttributes(nodeId);
		showNodeDetails(nodeId, nodeData);
	});

	sigmaInstance.on("clickEdge", (event) => {
		const edgeId = event.edge;
		const edgeData = graphInstance.getEdgeAttributes(edgeId);
		showEdgeDetails(edgeId, edgeData);
	});
}

function applyForceLayout(graph) {
	// Simple force-directed layout algorithm
	const nodes = graph.nodes();
	const edges = graph.edges();

	// Initialize positions if not set
	nodes.forEach((node) => {
		const attrs = graph.getNodeAttributes(node);
		if (!attrs.x || !attrs.y) {
			graph.setNodeAttribute(node, "x", Math.random() * 100);
			graph.setNodeAttribute(node, "y", Math.random() * 100);
		}
	});

	// Run simple force simulation
	for (let i = 0; i < 100; i++) {
		nodes.forEach((nodeA) => {
			let fx = 0,
				fy = 0;
			const posA = graph.getNodeAttributes(nodeA);

			// Repulsion from other nodes
			nodes.forEach((nodeB) => {
				if (nodeA !== nodeB) {
					const posB = graph.getNodeAttributes(nodeB);
					const dx = posA.x - posB.x;
					const dy = posA.y - posB.y;
					const distance = Math.sqrt(dx * dx + dy * dy) || 1;
					const force = 500 / (distance * distance);
					fx += (dx / distance) * force;
					fy += (dy / distance) * force;
				}
			});

			// Attraction from connected nodes
			graph.neighbors(nodeA).forEach((neighbor) => {
				const posB = graph.getNodeAttributes(neighbor);
				const dx = posB.x - posA.x;
				const dy = posB.y - posA.y;
				const distance = Math.sqrt(dx * dx + dy * dy) || 1;
				const force = distance * 0.01;
				fx += (dx / distance) * force;
				fy += (dy / distance) * force;
			});

			// Update position
			graph.setNodeAttribute(nodeA, "x", posA.x + fx * 0.01);
			graph.setNodeAttribute(nodeA, "y", posA.y + fy * 0.01);
		});
	}
}

function showNodeDetails(nodeId, nodeData) {
	const details = `
        <div style="position: absolute; top: 10px; right: 10px; background: white; padding: 15px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 1000; max-width: 300px;">
            <h4 style="margin-bottom: 10px; color: #2c3e50;">Account Details</h4>
            <p><strong>Account ID:</strong> ${nodeId}</p>
            <p><strong>Risk Score:</strong> ${(
							nodeData.risk_score * 100
						).toFixed(1)}%</p>
            <p><strong>Risk Level:</strong> ${nodeData.risk_level.toUpperCase()}</p>
            <button onclick="this.parentElement.remove()" style="position: absolute; top: 5px; right: 5px; border: none; background: none; font-size: 16px; cursor: pointer;">×</button>
        </div>
    `;

	// Remove existing details
	const existing = elements.graphContainer.querySelector(
		'div[style*="position: absolute"]'
	);
	if (existing) existing.remove();

	elements.graphContainer.insertAdjacentHTML("beforeend", details);
}

function showEdgeDetails(edgeId, edgeData) {
	const details = `
        <div style="position: absolute; top: 10px; right: 10px; background: white; padding: 15px; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.15); z-index: 1000; max-width: 350px;">
            <h4 style="margin-bottom: 10px; color: #2c3e50;">Transaction Details</h4>
            <p><strong>Transaction ID:</strong> ${edgeData.transaction_id}</p>
            <p><strong>Amount:</strong> $${edgeData.amount.toLocaleString()}</p>
            <p><strong>Prediction:</strong> <span style="color: ${
							edgeData.prediction === "suspicious" ? "#e74c3c" : "#27ae60"
						};">${edgeData.prediction.toUpperCase()}</span></p>
            <p><strong>Anomaly Score:</strong> ${(
							edgeData.anomaly_score * 100
						).toFixed(1)}%</p>
            <p><strong>Explanation:</strong> ${edgeData.explanation}</p>
            <button onclick="this.parentElement.remove()" style="position: absolute; top: 5px; right: 5px; border: none; background: none; font-size: 16px; cursor: pointer;">×</button>
        </div>
    `;

	// Remove existing details
	const existing = elements.graphContainer.querySelector(
		'div[style*="position: absolute"]'
	);
	if (existing) existing.remove();

	elements.graphContainer.insertAdjacentHTML("beforeend", details);
}

function resetGraphCamera() {
	if (sigmaInstance) {
		sigmaInstance
			.getCamera()
			.animate({ x: 0.5, y: 0.5, ratio: 1 }, { duration: 500 });
	}
}

function toggleGraphLabels() {
	showLabels = !showLabels;
	if (sigmaInstance) {
		sigmaInstance.setSetting("renderLabels", showLabels);
		sigmaInstance.refresh();
	}
	elements.toggleLabelsBtn.innerHTML = showLabels
		? '<i class="fas fa-tags"></i> Hide Labels'
		: '<i class="fas fa-tags"></i> Show Labels';
}

// Utility Functions
function showLoading(show) {
	if (show) {
		elements.loadingOverlay.classList.add("show");
	} else {
		elements.loadingOverlay.classList.remove("show");
	}
}

function showLoadingWithProgress(show, title = "Processing...") {
	const loadingTitle = document.getElementById("loading-title");
	const loadingMessage = document.getElementById("loading-message");
	const progressBar = document.getElementById("progress-bar");
	const progressText = document.getElementById("progress-text");
	const uploadStates = document.getElementById("upload-states");

	if (show) {
		loadingTitle.textContent = title;
		loadingMessage.textContent = "Please wait while we process your request";
		progressBar.style.width = "0%";
		progressText.textContent = "0%";

		// Reset all states
		const states = uploadStates.querySelectorAll(".upload-state");
		states.forEach((state) => {
			state.classList.remove("active", "completed");
		});

		elements.loadingOverlay.classList.add("show");
	} else {
		elements.loadingOverlay.classList.remove("show");
	}
}

function updateProgress(percentage, message, currentState) {
	const progressBar = document.getElementById("progress-bar");
	const progressText = document.getElementById("progress-text");
	const loadingMessage = document.getElementById("loading-message");

	progressBar.style.width = `${percentage}%`;
	progressText.textContent = `${percentage}%`;
	loadingMessage.textContent = message;

	// Update state indicators
	const stateMap = {
		upload: "state-upload",
		validate: "state-validate",
		process: "state-process",
		analyze: "state-analyze",
	};

	// Mark previous states as completed
	Object.entries(stateMap).forEach(([key, id]) => {
		const element = document.getElementById(id);
		if (element) {
			element.classList.remove("active");
			if (key === currentState) {
				element.classList.add("active");
			} else if (getStateOrder(key) < getStateOrder(currentState)) {
				element.classList.add("completed");
			}
		}
	});
}

function getStateOrder(state) {
	const order = { upload: 1, validate: 2, process: 3, analyze: 4 };
	return order[state] || 0;
}

function displayError(container, message) {
	container.innerHTML = `
        <div class="result-header">
            <i class="fas fa-exclamation-circle"></i>
            <span>Error</span>
        </div>
        <p>${message}</p>
    `;
	container.className = "result-container result-danger show";
}

// Auto-refresh API status every 30 seconds
setInterval(checkAPIStatus, 30000);

// Load Sigma and Graphology scripts
const scriptSigma = document.createElement("script");
scriptSigma.src = "https://unpkg.com/sigma@2.4.0/build/sigma.min.js";
document.head.appendChild(scriptSigma);

const scriptGraphology = document.createElement("script");
scriptGraphology.src = "https://unpkg.com/graphology@0.24.1/dist/graphology.min.js";
document.head.appendChild(scriptGraphology);
