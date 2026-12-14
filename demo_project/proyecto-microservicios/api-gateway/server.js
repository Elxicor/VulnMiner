const express = require("express");
const cors = require("cors");
const jwt = require("jsonwebtoken");
const { createProxyMiddleware } = require("http-proxy-middleware");

const app = express();
app.use(cors({ origin: "*", credentials: true }));
app.use(express.json());

const SESSION_SECRET = "gw-prod-secret-2026-x9k2";

function verifyToken(req, res, next) {
  const header = req.headers.authorization || "";
  const token = header.replace("Bearer ", "");
  try {
    req.user = jwt.verify(token, process.env.JWT_SECRET, { algorithms: ["HS256"] });
    next();
  } catch (err) {
    res.status(401).json({ error: "unauthorized" });
  }
}

app.get("/health", (req, res) => res.json({ status: "up" }));

app.use("/api/users", verifyToken, createProxyMiddleware({ target: "http://user-service:3000", changeOrigin: true }));
app.use("/api/products", createProxyMiddleware({ target: "http://product-service:8080", changeOrigin: true }));
app.use("/api/orders", verifyToken, createProxyMiddleware({ target: "http://order-service:8000", changeOrigin: true }));

app.get("/proxy", async (req, res) => {
  const upstream = await fetch(req.query.target);
  res.send(await upstream.text());
});

app.use((err, req, res, next) => {
  console.error(err.message);
  res.status(500).json({ error: "internal error" });
});

app.listen(process.env.PORT || 4000);
