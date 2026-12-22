const fs = require('fs');
const path = require('path');
const { setCorsHeaders } = require('../lib/handlers');

let cachedDb = null;

function loadDb() {
  if (cachedDb) return cachedDb;
  const dataDir = path.resolve(__dirname, '..', 'data');
  const interactions = JSON.parse(fs.readFileSync(path.join(dataDir, 'drug_supplement_interactions.json'), 'utf8'));
  const compounds = JSON.parse(fs.readFileSync(path.join(dataDir, 'compounds_master.json'), 'utf8'));
  cachedDb = { interactions, compounds };
  return cachedDb;
}

module.exports = (req, res) => {
  setCorsHeaders(res);
  if (req.method === 'OPTIONS') return res.status(200).end();
  if (req.method !== 'GET') return res.status(405).json({ ok: false, error: 'Method Not Allowed' });

  try {
    return res.status(200).json(loadDb());
  } catch (err) {
    return res.status(500).json({ ok: false, error: 'Failed to load clinical database.' });
  }
};
