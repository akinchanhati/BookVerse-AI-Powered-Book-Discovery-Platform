📚 AI-Powered Book Discovery System

An advanced Django-based web application that enables users to discover books and authors using AI-powered search. The system integrates both online GenAI APIs and a local LLaMA 3 model, ensuring functionality even without internet connectivity.

🚀 Features
🔐 Authentication System
User registration and login required to access search functionality
Secure authentication using Django’s built-in auth system
🤖 AI-Powered Search
Search books by author name or book title
Uses:
🌐 Online GenAI APIs (for real-time data)
💻 Local LLaMA 3 model (offline capability)
Automatically fetches missing data if not available in the database
🧠 Intelligent Data Caching
Stores fetched results into the database
Avoids repeated API/model calls
Improves performance and response time
⚡ AJAX-Based Dynamic UI
Real-time search without page reload
Dynamic filtering and updates
Smooth and responsive user experience
📖 Book Details
View detailed information:
Title
Author
Description
Cover Image
Source Link
PDF (if available)
🔎 Advanced Filtering
Filter books dynamically based on search input
Fast and efficient query handling
🏗️ Tech Stack
Backend
Python
Django
Frontend
HTML, CSS, Bootstrap
JavaScript (AJAX)
AI / ML
GenAI API (Online)
LLaMA 3 (Local Model via Ollama)
Database
SQLite (Development)
PostgreSQL (Production ready)
Other Tools
Requests (API calls)
JSON handling
Django ORM
