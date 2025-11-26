// Simple Express server that serves a static upload form and forwards uploaded images to the Python backend
const express = require('express');
const multer = require('multer');
const axios = require('axios');
const fs = require('fs');
const path = require('path');

const UPLOAD_DIR = path.join(__dirname, 'uploads');
if (!fs.existsSync(UPLOAD_DIR)) fs.mkdirSync(UPLOAD_DIR, {recursive: true});

const storage = multer.diskStorage({
  destination: (req, file, cb) => cb(null, UPLOAD_DIR),
  filename: (req, file, cb) => cb(null, Date.now() + '-' + file.originalname)
});
const upload = multer({ storage });

const app = express();
app.use(express.static(path.join(__dirname, 'public')));

// Change this to your Python backend endpoint if running elsewhere
const PY_BACKEND = process.env.PY_BACKEND || 'http://localhost:5000/analyze';

app.post('/upload', upload.single('photo'), async (req, res) => {
  if (!req.file) return res.status(400).send('No file uploaded.');
  try {
    const form = new (require('form-data'))();
    form.append('photo', fs.createReadStream(req.file.path));
    const response = await axios.post(PY_BACKEND, form, {
      headers: form.getHeaders(),
      maxContentLength: Infinity,
      maxBodyLength: Infinity
    });
    // Optionally delete uploaded file after forwarding
    fs.unlinkSync(req.file.path);
    res.json(response.data);
  } catch (err) {
    console.error(err?.response?.data || err.message || err);
    res.status(500).json({error: 'Analysis failed', details: err?.message || err});
  }
});

const PORT = process.env.PORT || 3000;
app.listen(PORT, () => {
  console.log(`Node server listening on http://localhost:${PORT} (forwarding to ${PY_BACKEND})`);
});
