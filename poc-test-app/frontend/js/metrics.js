/**
 * Metrics tracking for NVIDIA Translation POC
 * Tracks latency, quality, and performance metrics
 */

class MetricsTracker {
    constructor() {
        this.metrics = {
            capture: [],
            asr: [],
            translation: [],
            tts: [],
            lipsync: [],
            total: []
        };

        this.maxSamples = 100; // Keep last 100 samples
        this.updateInterval = null;
    }

    /**
     * Add a metric sample
     */
    addSample(category, value) {
        if (!this.metrics[category]) {
            console.warn('Unknown metric category:', category);
            return;
        }

        this.metrics[category].push({
            value: value,
            timestamp: Date.now()
        });

        // Keep only last N samples
        if (this.metrics[category].length > this.maxSamples) {
            this.metrics[category].shift();
        }
    }

    /**
     * Get average value for a metric
     */
    getAverage(category) {
        if (!this.metrics[category] || this.metrics[category].length === 0) {
            return 0;
        }

        const sum = this.metrics[category].reduce((acc, sample) => acc + sample.value, 0);
        return Math.round(sum / this.metrics[category].length);
    }

    /**
     * Get latest value for a metric
     */
    getLatest(category) {
        if (!this.metrics[category] || this.metrics[category].length === 0) {
            return 0;
        }

        return this.metrics[category][this.metrics[category].length - 1].value;
    }

    /**
     * Get percentile value (e.g., p95, p99)
     */
    getPercentile(category, percentile = 95) {
        if (!this.metrics[category] || this.metrics[category].length === 0) {
            return 0;
        }

        const values = this.metrics[category].map(s => s.value).sort((a, b) => a - b);
        const index = Math.ceil((percentile / 100) * values.length) - 1;
        return values[index] || 0;
    }

    /**
     * Get all statistics for a metric
     */
    getStats(category) {
        if (!this.metrics[category] || this.metrics[category].length === 0) {
            return {
                avg: 0,
                min: 0,
                max: 0,
                p50: 0,
                p95: 0,
                p99: 0,
                count: 0
            };
        }

        const values = this.metrics[category].map(s => s.value).sort((a, b) => a - b);

        return {
            avg: this.getAverage(category),
            min: Math.min(...values),
            max: Math.max(...values),
            p50: values[Math.floor(values.length * 0.5)] || 0,
            p95: values[Math.floor(values.length * 0.95)] || 0,
            p99: values[Math.floor(values.length * 0.99)] || 0,
            count: values.length
        };
    }

    /**
     * Update metrics from server data
     */
    updateFromServer(data) {
        if (data.capture) this.addSample('capture', data.capture);
        if (data.asr) this.addSample('asr', data.asr);
        if (data.translation) this.addSample('translation', data.translation);
        if (data.tts) this.addSample('tts', data.tts);
        if (data.lipsync) this.addSample('lipsync', data.lipsync);
        if (data.total) this.addSample('total', data.total);
    }

    /**
     * Get summary of all metrics
     */
    getSummary() {
        return {
            capture: this.getStats('capture'),
            asr: this.getStats('asr'),
            translation: this.getStats('translation'),
            tts: this.getStats('tts'),
            lipsync: this.getStats('lipsync'),
            total: this.getStats('total')
        };
    }

    /**
     * Check if latency is within acceptable range
     */
    isLatencyAcceptable(targetMs = 500) {
        const totalLatency = this.getLatest('total');
        return totalLatency > 0 && totalLatency <= targetMs;
    }

    /**
     * Get quality level based on latency
     */
    getQualityLevel() {
        const totalLatency = this.getLatest('total');

        if (totalLatency === 0) {
            return { level: 'unknown', color: '#cbd5e0', text: 'N/A' };
        } else if (totalLatency < 500) {
            return { level: 'excellent', color: '#28a745', text: 'Excellent' };
        } else if (totalLatency < 1000) {
            return { level: 'good', color: '#ffc107', text: 'Good' };
        } else if (totalLatency < 2000) {
            return { level: 'fair', color: '#fd7e14', text: 'Fair' };
        } else {
            return { level: 'poor', color: '#dc3545', text: 'Poor' };
        }
    }

    /**
     * Reset all metrics
     */
    reset() {
        for (const category in this.metrics) {
            this.metrics[category] = [];
        }
    }

    /**
     * Export metrics as CSV
     */
    exportCSV() {
        const lines = ['timestamp,capture,asr,translation,tts,lipsync,total'];

        const maxLength = Math.max(
            ...Object.values(this.metrics).map(arr => arr.length)
        );

        for (let i = 0; i < maxLength; i++) {
            const row = [
                this.metrics.capture[i]?.timestamp || '',
                this.metrics.capture[i]?.value || '',
                this.metrics.asr[i]?.value || '',
                this.metrics.translation[i]?.value || '',
                this.metrics.tts[i]?.value || '',
                this.metrics.lipsync[i]?.value || '',
                this.metrics.total[i]?.value || ''
            ];
            lines.push(row.join(','));
        }

        return lines.join('\n');
    }

    /**
     * Download metrics as CSV file
     */
    downloadCSV() {
        const csv = this.exportCSV();
        const blob = new Blob([csv], { type: 'text/csv' });
        const url = window.URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = `metrics-${Date.now()}.csv`;
        a.click();
        window.URL.revokeObjectURL(url);
    }
}

/**
 * Cost calculator
 */
class CostCalculator {
    constructor() {
        this.startTime = null;
        this.costPerHour = 1.11; // $0.38 (VM) + $0.73 (GPU)
        this.updateInterval = null;
    }

    /**
     * Start cost tracking
     */
    start() {
        this.startTime = Date.now();
        this.updateInterval = setInterval(() => this.update(), 1000);
    }

    /**
     * Stop cost tracking
     */
    stop() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
            this.updateInterval = null;
        }
    }

    /**
     * Get elapsed time in hours
     */
    getElapsedHours() {
        if (!this.startTime) return 0;
        const elapsed = Date.now() - this.startTime;
        return elapsed / (1000 * 60 * 60);
    }

    /**
     * Get current cost
     */
    getCurrentCost() {
        return this.getElapsedHours() * this.costPerHour;
    }

    /**
     * Update cost display
     */
    update() {
        const cost = this.getCurrentCost();
        const hours = this.getElapsedHours();

        const costElement = document.getElementById('current-cost');
        const hoursElement = document.getElementById('elapsed-hours');

        if (costElement) {
            costElement.textContent = `$${cost.toFixed(2)}`;
        }

        if (hoursElement) {
            hoursElement.textContent = `${hours.toFixed(2)}h`;
        }
    }

    /**
     * Get estimated cost for duration
     */
    estimateCost(hours) {
        return hours * this.costPerHour;
    }

    /**
     * Format cost for display
     */
    formatCost(cost) {
        return `$${cost.toFixed(2)}`;
    }
}

/**
 * Performance monitor
 */
class PerformanceMonitor {
    constructor() {
        this.fps = 0;
        this.lastFrameTime = Date.now();
        this.frameCount = 0;
        this.updateInterval = null;
    }

    /**
     * Start monitoring
     */
    start(videoElement) {
        if (!videoElement) {
            console.warn('No video element provided for performance monitoring');
            return;
        }

        this.updateInterval = setInterval(() => {
            this.updateFPS(videoElement);
        }, 1000);
    }

    /**
     * Stop monitoring
     */
    stop() {
        if (this.updateInterval) {
            clearInterval(this.updateInterval);
            this.updateInterval = null;
        }
    }

    /**
     * Update FPS calculation
     */
    updateFPS(videoElement) {
        const now = Date.now();
        const elapsed = (now - this.lastFrameTime) / 1000;

        if (elapsed > 0) {
            this.fps = Math.round(this.frameCount / elapsed);
            this.frameCount = 0;
            this.lastFrameTime = now;

            const fpsElement = document.getElementById('fps');
            if (fpsElement) {
                fpsElement.textContent = `${this.fps} fps`;
            }
        }
    }

    /**
     * Increment frame count
     */
    incrementFrameCount() {
        this.frameCount++;
    }
}

// Export for use in HTML pages
if (typeof module !== 'undefined' && module.exports) {
    module.exports = { MetricsTracker, CostCalculator, PerformanceMonitor };
}
