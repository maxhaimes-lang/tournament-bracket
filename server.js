const express = require('express');
const fs = require('fs');
const path = require('path');
const { v4: uuidv4 } = require('uuid');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));

const DATA_DIR = path.join(__dirname, 'data');

// Helper to read/write JSON files
function readJSON(filename) {
  return JSON.parse(fs.readFileSync(path.join(DATA_DIR, filename), 'utf8'));
}
function writeJSON(filename, data) {
  fs.writeFileSync(path.join(DATA_DIR, filename), JSON.stringify(data, null, 2));
}

// ─── API: Teams / Bracket Config ───────────────────────────────────
app.get('/api/teams', (req, res) => {
  res.json(readJSON('teams.json'));
});

app.put('/api/teams', (req, res) => {
  writeJSON('teams.json', req.body);
  res.json({ success: true });
});

// ─── API: Submissions ──────────────────────────────────────────────
app.get('/api/submissions', (req, res) => {
  res.json(readJSON('submissions.json'));
});

app.post('/api/submissions', (req, res) => {
  const submissions = readJSON('submissions.json');
  const submission = {
    id: uuidv4(),
    name: req.body.name,
    picks: req.body.picks,   // { QF1, QF2, QF3, QF4, SF1, SF2, FINAL }
    timestamp: new Date().toISOString()
  };
  submissions.push(submission);
  writeJSON('submissions.json', submissions);
  res.json({ success: true, id: submission.id });
});

app.delete('/api/submissions/:id', (req, res) => {
  let submissions = readJSON('submissions.json');
  submissions = submissions.filter(s => s.id !== req.params.id);
  writeJSON('submissions.json', submissions);
  res.json({ success: true });
});

// ─── API: Results (actual game outcomes) ───────────────────────────
app.get('/api/results', (req, res) => {
  res.json(readJSON('results.json'));
});

app.put('/api/results', (req, res) => {
  writeJSON('results.json', req.body);
  res.json({ success: true });
});

// ─── Serve pages ───────────────────────────────────────────────────
app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});
app.get('/admin', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'admin.html'));
});

app.listen(PORT, () => {
  console.log(`\n🏆 Tournament Bracket App running at http://localhost:${PORT}`);
  console.log(`   Bracket page:  http://localhost:${PORT}/`);
  console.log(`   Admin panel:   http://localhost:${PORT}/admin\n`);
});
