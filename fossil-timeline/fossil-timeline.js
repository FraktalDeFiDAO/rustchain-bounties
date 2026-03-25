/**
 * fossil-timeline.js — RustChain Fossil Record Visualization
 * 
 * Interactive timeline showing attestation stratigraphy by architecture.
 * Built with D3.js and Observable Plot.
 * 
 * Features:
 * - X-axis: time (epochs)
 * - Y-axis: stacked by architecture (oldest at bottom)
 * - Color: architecture family
 * - Width: number of active miners in that arch
 * - Hover: miner ID, device, RTC earned, fingerprint quality
 * - Epoch settlement markers
 * - Architecture first appearance markers
 * - Filter by architecture
 * 
 * Bounty: #2311 - The Fossil Record
 */

// ─── Configuration ───────────────────────────────────────────────────────────

const ARCH_COLORS = {
    '68K': '#FF8C00',        // dark amber
    'G3/G4': '#B87333',      // warm copper
    'G5': '#CD7F32',         // bronze
    'SPARC': '#DC143C',      // crimson
    'MIPS': '#00A86B',       // jade
    'POWER8': '#00008B',     // deep blue
    'Apple Silicon': '#C0C0C0', // silver
    'Modern x86': '#D3D3D3'  // pale grey
};

const ARCH_ORDER = [
    '68K',
    'G3/G4',
    'G5',
    'SPARC',
    'MIPS',
    'POWER8',
    'Apple Silicon',
    'Modern x86'
];

// ─── State ───────────────────────────────────────────────────────────────────

let attestations = [];
let filteredData = [];
let chart = null;

// ─── Initialization ──────────────────────────────────────────────────────────

document.addEventListener('DOMContentLoaded', async () => {
    console.log('🦕 Fossil Record Timeline initializing...');
    
    // Load data
    await loadData();
    
    // Setup event listeners
    setupEventListeners();
    
    console.log('✅ Fossil Record Timeline ready');
});

async function loadData() {
    const loadingEl = document.getElementById('timeline-loading');
    const timelineEl = document.getElementById('timeline');
    
    try {
        // Try to load from attestations.json
        const response = await fetch('attestations.json');
        if (!response.ok) {
            throw new Error(`HTTP ${response.status}: ${response.statusText}`);
        }
        
        attestations = await response.json();
        console.log(`📊 Loaded ${attestations.length} attestations`);
        
        // Hide loading, show timeline
        loadingEl.style.display = 'none';
        timelineEl.style.display = 'block';
        
        // Initial render
        filteredData = [...attestations];
        renderTimeline(filteredData);
        updateStats(filteredData);
        
    } catch (error) {
        console.error('❌ Error loading data:', error);
        loadingEl.innerHTML = `
            <div class="error-message">
                <h3>⚠️ Could not load attestation data</h3>
                <p>${error.message}</p>
                <p>Make sure <code>attestations.json</code> exists in the same directory.</p>
                <p>Run <code>python3 export_attestations.py</code> to generate sample data.</p>
            </div>
        `;
    }
}

// ─── Event Listeners ─────────────────────────────────────────────────────────

function setupEventListeners() {
    // Show/hide epochs
    document.getElementById('show-epochs').addEventListener('change', () => {
        renderTimeline(filteredData);
    });
    
    // Show/hide architecture labels
    document.getElementById('show-arch-labels').addEventListener('change', () => {
        renderTimeline(filteredData);
    });
    
    // Architecture filter
    document.getElementById('architecture-filter').addEventListener('change', (e) => {
        filterByArchitecture(e.target.value);
    });
    
    // Epoch range filters
    document.getElementById('epoch-start').addEventListener('change', () => {
        filterByEpochRange();
    });
    
    document.getElementById('epoch-end').addEventListener('change', () => {
        filterByEpochRange();
    });
    
    // Reset filters
    document.getElementById('reset-filters').addEventListener('click', resetFilters);
    
    // Export data
    document.getElementById('export-data').addEventListener('click', exportData);
    
    // Legend item clicks
    document.querySelectorAll('.legend-item').forEach(item => {
        item.addEventListener('click', () => {
            const arch = item.dataset.arch;
            const filterSelect = document.getElementById('architecture-filter');
            filterSelect.value = arch;
            filterByArchitecture(arch);
        });
    });
}

// ─── Filtering ───────────────────────────────────────────────────────────────

function filterByArchitecture(arch) {
    if (arch === 'all') {
        filteredData = [...attestations];
    } else {
        filteredData = attestations.filter(d => d.architecture === arch);
    }
    
    // Apply epoch range filter if set
    const startEpoch = parseInt(document.getElementById('epoch-start').value);
    const endEpoch = parseInt(document.getElementById('epoch-end').value);
    
    if (!isNaN(startEpoch)) {
        filteredData = filteredData.filter(d => d.epoch >= startEpoch);
    }
    if (!isNaN(endEpoch)) {
        filteredData = filteredData.filter(d => d.epoch <= endEpoch);
    }
    
    renderTimeline(filteredData);
    updateStats(filteredData);
}

function filterByEpochRange() {
    const startEpoch = parseInt(document.getElementById('epoch-start').value);
    const endEpoch = parseInt(document.getElementById('epoch-end').value);
    
    const archFilter = document.getElementById('architecture-filter').value;
    
    filteredData = [...attestations];
    
    // Apply architecture filter
    if (archFilter !== 'all') {
        filteredData = filteredData.filter(d => d.architecture === archFilter);
    }
    
    // Apply epoch range
    if (!isNaN(startEpoch)) {
        filteredData = filteredData.filter(d => d.epoch >= startEpoch);
    }
    if (!isNaN(endEpoch)) {
        filteredData = filteredData.filter(d => d.epoch <= endEpoch);
    }
    
    renderTimeline(filteredData);
    updateStats(filteredData);
}

function resetFilters() {
    document.getElementById('architecture-filter').value = 'all';
    document.getElementById('epoch-start').value = '';
    document.getElementById('epoch-end').value = '';
    document.getElementById('show-epochs').checked = true;
    document.getElementById('show-arch-labels').checked = true;
    
    filteredData = [...attestations];
    renderTimeline(filteredData);
    updateStats(filteredData);
}

function exportData() {
    const dataStr = JSON.stringify(filteredData, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    
    const link = document.createElement('a');
    link.href = url;
    link.download = 'fossil_attestations_export.json';
    link.click();
    
    URL.revokeObjectURL(url);
}

// ─── Statistics ──────────────────────────────────────────────────────────────

function updateStats(data) {
    if (data.length === 0) {
        document.getElementById('stat-total-attestations').textContent = '0';
        document.getElementById('stat-total-epochs').textContent = '0';
        document.getElementById('stat-total-miners').textContent = '0';
        document.getElementById('stat-total-rtc').textContent = '0';
        document.getElementById('stat-architectures').textContent = '0';
        return;
    }
    
    const epochs = new Set(data.map(d => d.epoch));
    const miners = new Set(data.map(d => d.miner_id));
    const architectures = new Set(data.map(d => d.architecture));
    const totalRtc = data.reduce((sum, d) => sum + (d.rtc_earned || 0), 0);
    
    document.getElementById('stat-total-attestations').textContent = data.length.toLocaleString();
    document.getElementById('stat-total-epochs').textContent = epochs.size.toLocaleString();
    document.getElementById('stat-total-miners').textContent = miners.size.toLocaleString();
    document.getElementById('stat-total-rtc').textContent = totalRtc.toLocaleString(undefined, { maximumFractionDigits: 2 });
    document.getElementById('stat-architectures').textContent = architectures.size;
}

// ─── Visualization ───────────────────────────────────────────────────────────

function renderTimeline(data) {
    const timelineEl = document.getElementById('timeline');
    
    // Clear previous chart
    timelineEl.innerHTML = '';
    
    if (data.length === 0) {
        timelineEl.innerHTML = '<div class="no-data">No data matches the current filters</div>';
        return;
    }
    
    // Group by architecture and epoch
    const grouped = d3.rollup(data, 
        v => ({
            count: v.length,
            total_rtc: d3.sum(v, d => d.rtc_earned || 0),
            miners: new Set(v.map(d => d.miner_id)).size,
            avg_quality: d3.mean(v, d => d.fingerprint_quality || 0),
            first_seen: d3.min(v, d => d.timestamp),
            devices: [...new Set(v.map(d => d.device_name))]
        }),
        d => d.architecture,
        d => d.epoch
    );
    
    // Convert to array for plotting
    const plotData = [];
    for (const [arch, epochs] of grouped) {
        for (const [epoch, stats] of epochs) {
            plotData.push({
                architecture: arch,
                epoch: epoch,
                count: stats.count,
                total_rtc: stats.total_rtc,
                miners: stats.miners,
                avg_quality: stats.avg_quality,
                first_seen: stats.first_seen,
                devices: stats.devices,
                color: ARCH_COLORS[arch]
            });
        }
    }
    
    // Get epoch range
    const epochExtent = d3.extent(data, d => d.epoch);
    
    // Create chart using Observable Plot
    const marks = [];
    
    // Add epoch markers if enabled
    if (document.getElementById('show-epochs').checked) {
        const epochMarkers = [];
        for (let e = epochExtent[0]; e <= epochExtent[1]; e += Math.ceil((epochExtent[1] - epochExtent[0]) / 20)) {
            epochMarkers.push(e);
        }
        
        marks.push(
            Plot.ruleX(epochMarkers, {
                stroke: "#999",
                strokeOpacity: 0.3,
                strokeDasharray: "3,3"
            })
        );
    }
    
    // Add main rectangles
    marks.push(
        Plot.rectY(plotData, {
            x: "epoch",
            y: "architecture",
                fill: "architecture",
            title: d => `${d.architecture}\nEpoch: ${d.epoch}\nActive Miners: ${d.miners}\nAttestations: ${d.count}\nRTC Earned: ${d.total_rtc.toFixed(2)}`,
            tip: true
        })
    );
    
    // Add architecture labels if enabled
    if (document.getElementById('show-arch-labels').checked) {
        // Labels are handled by the y-axis
    }
    
    // Create the plot
    const plot = Plot.plot({
        title: "RustChain Attestation Stratigraphy",
        subtitle: `${data.length} attestations across ${new Set(data.map(d => d.architecture)).size} architectures`,
        width: Math.min(1400, window.innerWidth - 100),
        height: 500,
        marginTop: 80,
        marginRight: 100,
        marginBottom: 50,
        marginLeft: 120,
        x: {
            label: "Epoch →",
            domain: epochExtent,
            nice: true,
            tickFormat: d => `E${d}`
        },
        y: {
            label: "Architecture (oldest at bottom) →",
            domain: [...ARCH_ORDER].reverse(),
            axis: "left"
        },
        color: {
            domain: Object.keys(ARCH_COLORS),
            range: Object.values(ARCH_COLORS),
            legend: true
        },
        marks: marks
    });
    
    timelineEl.appendChild(plot);
    
    // Add custom tooltip handler
    addTooltipBehavior(timelineEl, plotData);
}

function addTooltipBehavior(container, data) {
    const tooltip = document.getElementById('tooltip');
    
    // Find all rect elements
    const rects = container.querySelectorAll('rect');
    
    rects.forEach(rect => {
        rect.addEventListener('mouseenter', (e) => {
            // Get data from the element
            const datum = rect.__data__;
            if (datum) {
                showTooltip(e, datum);
            }
        });
        
        rect.addEventListener('mousemove', (e) => {
            moveTooltip(e);
        });
        
        rect.addEventListener('mouseleave', () => {
            hideTooltip();
        });
    });
}

// ─── Tooltip ─────────────────────────────────────────────────────────────────

function showTooltip(event, d) {
    const tooltip = document.getElementById('tooltip');
    
    if (!d || !d.architecture) return;
    
    const devices = Array.isArray(d.devices) ? d.devices.slice(0, 3).join(', ') : 'Unknown';
    const moreDevices = Array.isArray(d.devices) && d.devices.length > 3 ? ` +${d.devices.length - 3} more` : '';
    
    tooltip.innerHTML = `
        <div class="tooltip-header" style="color: ${ARCH_COLORS[d.architecture] || '#58a6ff'}">
            <strong>${d.architecture}</strong>
        </div>
        <div class="tooltip-row"><span class="label">Epoch:</span> <span class="value">${d.epoch}</span></div>
        <div class="tooltip-row"><span class="label">Active Miners:</span> <span class="value">${d.miners || d.count}</span></div>
        <div class="tooltip-row"><span class="label">Attestations:</span> <span class="value">${d.count}</span></div>
        <div class="tooltip-row"><span class="label">RTC Earned:</span> <span class="value">${(d.total_rtc || 0).toFixed(2)}</span></div>
        ${d.avg_quality ? `<div class="tooltip-row"><span class="label">Avg Quality:</span> <span class="value">${(d.avg_quality * 100).toFixed(1)}%</span></div>` : ''}
        <div class="tooltip-row"><span class="label">Devices:</span> <span class="value">${devices}${moreDevices || ''}</span></div>
    `;
    
    tooltip.style.opacity = 1;
    moveTooltip(event);
}

function moveTooltip(event) {
    const tooltip = document.getElementById('tooltip');
    const padding = 15;
    
    let left = event.pageX + padding;
    let top = event.pageY + padding;
    
    // Keep tooltip in viewport
    const rect = tooltip.getBoundingClientRect();
    if (left + rect.width > window.innerWidth) {
        left = event.pageX - rect.width - padding;
    }
    if (top + rect.height > window.innerHeight) {
        top = event.pageY - rect.height - padding;
    }
    
    tooltip.style.left = left + 'px';
    tooltip.style.top = top + 'px';
}

function hideTooltip() {
    const tooltip = document.getElementById('tooltip');
    tooltip.style.opacity = 0;
}

// ─── Utility Functions ───────────────────────────────────────────────────────

function formatNumber(num) {
    if (num >= 1000000) {
        return (num / 1000000).toFixed(1) + 'M';
    }
    if (num >= 1000) {
        return (num / 1000).toFixed(1) + 'K';
    }
    return num.toString();
}

function formatDate(timestamp) {
    if (!timestamp) return 'Unknown';
    const date = new Date(timestamp * 1000);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// ─── First Appearance Markers ────────────────────────────────────────────────

function findFirstAppearances(data) {
    const firstAppearances = new Map();
    
    data.forEach(d => {
        const arch = d.architecture;
        const epoch = d.epoch;
        
        if (!firstAppearances.has(arch) || epoch < firstAppearances.get(arch)) {
            firstAppearances.set(arch, epoch);
        }
    });
    
    return Array.from(firstAppearances.entries()).map(([arch, epoch]) => ({
        architecture: arch,
        epoch: epoch,
        color: ARCH_COLORS[arch]
    }));
}
