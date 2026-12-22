require('dotenv').config();
const express = require('express');
const cors = require('cors');
const path = require('path');

const app = express();
const PORT = process.env.PORT || 3000;

app.use(cors());
app.use(express.json({
  limit: '25mb',
  verify: (req, res, buf) => {
    req.rawBody = buf.toString('utf8');
  }
}));
app.use(express.urlencoded({ extended: true }));
app.use(express.static(path.join(__dirname)));

app.all('/api/status', require('./api/status'));
app.all('/api/database', require('./api/database'));
app.all('/api/scan', require('./api/scan'));
app.all('/api/dodo/initialize', require('./api/dodo/initialize'));
app.all('/api/deliver-pdf', require('./api/deliver-pdf'));
app.all('/api/verify-payment', require('./api/verify-payment'));
app.all('/api/webhooks/dodo', require('./api/webhooks/dodo'));
app.all('/api/webhooks/whop', require('./api/webhooks/whop'));
app.all('/api/waitlist', require('./api/waitlist'));

if (require.main === module) {
  app.listen(PORT, () => {
    console.log(`⚡ CabinetScan AI running at http://localhost:${PORT}`);
  });
}

module.exports = app;
