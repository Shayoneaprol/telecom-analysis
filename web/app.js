const express = require('express');
const mysql = require('mysql2');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const cors = require('cors');
const path = require('path');

const app = express();
const port = 3000;

app.use(cors());
app.use(express.json());
app.use(express.static(path.join(__dirname, 'public')));
app.use(express.static(__dirname, {
  maxAge: '1d',
  setHeaders: function(res, filePath) {
    if (filePath.endsWith('.js')) {
      res.setHeader('Cache-Control', 'public, max-age=86400');
    }
  }
}));
app.set('view engine', 'ejs');

const DB_CONFIG = {
  host: 'localhost',
  user: 'root',
  password: 'Shayone214515',
  database: 'telecom'
};

const db = mysql.createConnection(DB_CONFIG);

db.connect((err) => {
  if (err) {
    console.error('MySQL连接失败:', err.message);
    console.error('请检查MySQL配置，修改app.js中的DB_CONFIG');
    console.error('当前配置:', JSON.stringify(DB_CONFIG));
    console.log('Web服务器已启动，但数据库不可用');
  } else {
    console.log('MySQL connected');
  }
});

const SECRET_KEY = 'telecom_analysis_secret_key';

function authenticateToken(req, res, next) {
  const token = req.headers['authorization'];
  if (!token) return res.status(401).json({ error: 'Access denied' });
  
  jwt.verify(token, SECRET_KEY, (err, user) => {
    if (err) return res.status(403).json({ error: 'Invalid token' });
    req.user = user;
    next();
  });
}

app.post('/api/register', async (req, res) => {
  const { username, password } = req.body;
  const hashedPassword = await bcrypt.hash(password, 10);
  
  db.query('INSERT INTO user (username, password) VALUES (?, ?)', [username, hashedPassword], (err, result) => {
    if (err) {
      if (err.code === 'ER_DUP_ENTRY') {
        return res.status(400).json({ error: 'Username already exists' });
      }
      return res.status(500).json({ error: 'Registration failed' });
    }
    res.status(201).json({ message: 'Registration successful', user_id: result.insertId });
  });
});

app.post('/api/login', async (req, res) => {
  const { username, password } = req.body;
  
  db.query('SELECT * FROM user WHERE username = ?', [username], async (err, results) => {
    if (err) return res.status(500).json({ error: 'Login failed' });
    if (results.length === 0) return res.status(401).json({ error: 'Invalid credentials' });
    
    const user = results[0];
    const validPassword = await bcrypt.compare(password, user.password);
    
    if (!validPassword) return res.status(401).json({ error: 'Invalid credentials' });
    
    const token = jwt.sign({ user_id: user.user_id, username: user.username }, SECRET_KEY, { expiresIn: '1h' });
    res.json({ token, user_id: user.user_id, username: user.username });
  });
});

app.get('/api/dashboard/area_channel', authenticateToken, (req, res) => {
  db.query('SELECT * FROM v_area_channel', (err, results) => {
    if (err) return res.status(500).json({ error: 'Failed to fetch data' });
    res.json(results);
  });
});

app.get('/api/dashboard/area_requesttype', authenticateToken, (req, res) => {
  db.query('SELECT * FROM v_area_requesttype', (err, results) => {
    if (err) return res.status(500).json({ error: 'Failed to fetch data' });
    res.json(results);
  });
});

app.get('/api/dashboard/channelno', authenticateToken, (req, res) => {
  db.query('SELECT * FROM v_channelno', (err, results) => {
    if (err) return res.status(500).json({ error: 'Failed to fetch data' });
    res.json(results);
  });
});

app.get('/', (req, res) => {
  res.render('login');
});

app.get('/dashboard', (req, res) => {
  res.render('dashboard');
});

app.listen(port, () => {
  console.log(`Server running on http://localhost:${port}`);
});