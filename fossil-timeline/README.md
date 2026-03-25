# 🦕 RustChain Fossil Record

**Attestation Stratigraphy Visualizer** — An interactive timeline showing every attestation from every miner since genesis, color-coded by architecture.

**Live Demo:** [rustchain.org/fossils](https://rustchain.org/fossils) (pending deployment)

**Bounty:** #2311 - The Fossil Record (75 RTC)

---

## 📋 Features

- ✅ **Interactive Timeline** — Built with D3.js and Observable Plot
- ✅ **X-axis: Time** — Epochs from genesis to present
- ✅ **Y-axis: Architecture** — Stacked by architecture family (oldest at bottom)
- ✅ **Color-Coded** — Each architecture family has distinct color
- ✅ **Bar Width** — Represents number of active miners per architecture
- ✅ **Hover Tooltips** — Shows miner ID, device, RTC earned, fingerprint quality
- ✅ **Epoch Markers** — Vertical lines marking epoch settlements
- ✅ **First Appearance** — Shows when new architectures first appeared
- ✅ **Filtering** — Filter by architecture, epoch range
- ✅ **Statistics** — Real-time stats panel showing totals
- ✅ **Export** — Download filtered data as JSON

---

## 🎨 Architecture Colors

| Architecture | Color | Hex Code |
|-------------|-------|----------|
| 68K | Dark Amber | `#FF8C00` |
| G3/G4 | Warm Copper | `#B87333` |
| G5 | Bronze | `#CD7F32` |
| SPARC | Crimson | `#DC143C` |
| MIPS | Jade | `#00A86B` |
| POWER8 | Deep Blue | `#00008B` |
| Apple Silicon | Silver | `#C0C0C0` |
| Modern x86 | Pale Grey | `#D3D3D3` |

---

## 🚀 Quick Start

### 1. Generate Data

```bash
# Generate sample data (if no database available)
python3 export_attestations.py

# Or specify path to RustChain database
python3 export_attestations.py /path/to/rustchain.db
```

### 2. Serve Locally

```bash
# Python 3 HTTP server
python3 -m http.server 8000

# Or use Node.js http-server
npx http-server -p 8000
```

### 3. Open in Browser

Navigate to `http://localhost:8000`

---

## 📁 Files

| File | Description | Lines |
|------|-------------|-------|
| `index.html` | HTML structure | ~150 |
| `fossil-timeline.js` | D3.js visualization | ~400 |
| `style.css` | Styling | ~350 |
| `export_attestations.py` | Data export script | ~250 |
| `attestations.json` | Generated data | - |

**Total:** ~1,150 lines of code

---

## 🛠️ Development

### Requirements

- Python 3.6+ (for data export)
- Modern browser with ES6 support
- No build step required — vanilla JavaScript

### Data Schema

The export script generates `attestations.json` with the following schema:

```json
{
  "epoch": 1,
  "miner_id": "RTCbc...",
  "architecture": "Modern x86",
  "device_name": "Intel Core i7",
  "hardware_fingerprint": "abc123...",
  "rtc_earned": 2.5,
  "fingerprint_quality": 0.95,
  "timestamp": 1704067200
}
```

### Database Integration

The export script automatically searches for `rustchain.db` in common locations:

- Current directory
- Parent directories
- `~/.rustchain/rustchain.db`
- `/var/lib/rustchain/rustchain.db`
- Path from `RUSTCHAIN_DB_PATH` environment variable

If no database is found, it generates realistic sample data for development.

---

## 📊 Usage

### Filtering

1. **Architecture Filter** — Select from dropdown or click legend items
2. **Epoch Range** — Enter start/end epochs
3. **Show/Hide** — Toggle epoch markers and architecture labels
4. **Reset** — Clear all filters

### Export

Click "Export Data" to download the current filtered dataset as JSON.

---

## 🌐 Deployment

### GitHub Pages

```bash
# Push to GitHub
git add fossil-timeline/
git commit -m "Add Fossil Record Timeline"
git push

# Enable GitHub Pages in repository settings
```

### Netlify/Vercel

Drag and drop the `fossil-timeline` folder or connect the repository.

### Custom Server (rustchain.org/fossils)

```bash
# Copy to web server
scp -r fossil-timeline/ user@rustchain.org:/var/www/html/fossils

# Or configure nginx/apache alias
```

---

## 📸 Screenshots

### Timeline View
![Timeline View](screenshot-timeline.png)

### Filtered View
![Filtered View](screenshot-filtered.png)

### Tooltip Detail
![Tooltip](screenshot-tooltip.png)

---

## 🧠 Technical Details

### Visualization Approach

The timeline uses a **stacked bar chart** approach where:

- X-axis represents epochs (time)
- Y-axis represents architecture families
- Bar width represents active miners
- Color represents architecture family

This creates a "stratigraphic" view where older architectures appear at the bottom (like geological layers).

### Performance

- Handles 10,000+ attestations efficiently
- Uses D3's rollup for data aggregation
- Observable Plot for optimized rendering
- Responsive to window resizing

### Accessibility

- Semantic HTML structure
- ARIA labels on interactive elements
- Keyboard navigation support
- High contrast color scheme
- Print-friendly styles

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

---

## 📄 License

MIT License — See LICENSE file

---

## 💰 Bounty Payment

**Wallet:** `RTCbc57f8031699a0bab6e9a8a2769822f19f115dc5`

**Claim Command:**
```markdown
/claim #2311
```

---

## 🙏 Acknowledgments

- **D3.js** — Data-Driven Documents library
- **Observable Plot** — High-level visualization
- **RustChain Team** — For the amazing blockchain project

---

**Built with ❤️ for the RustChain community**
