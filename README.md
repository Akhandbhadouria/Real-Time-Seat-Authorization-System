# Real-Time-Seat-Authorization-System

A high-performance, real-time ticket booking and QR-based seat authorization system built with Django.

## 🌟 Features
- **Live Movie Browsing:** Seamlessly fetches 'Now Playing' movies from the TMDB API.
- **Seat Mapping Engine:** Live grid showing available, booked, and selected seats for any specific movie screen.
- **QR Ticket Engine:** Generates a secure cryptographic UUID QR-Code for every successful booking and logs it to the database.
- **Hardware-Accelerated Verification Scanner:** Embedded native `BarcodeDetector` API QR-Scanner for instantaneous, lightning-fast physical ticket verification!
- **Interactive UI/UX:** Complete layout meticulously constructed using a breathtaking Light & Dark Claymorphism aesthetic with 3D shadows and tactile buttons.
- **Seat Animations:** 3D theater seat visualizations physically animate and pop open securely upon scanning an authorized live ticket!

## 🚀 Quickstart

1. Clone the repository:
   ```bash
   git clone https://github.com/Akhandbhadouria/Real-Time-Seat-Authorization-System.git
   cd Real-Time-Seat-Authorization-System
   ```
2. Set up the virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Setup your Environment Secrets:
   - Rename `.env.example` to `.env`
   - Paste in your TMDB API keys and a fresh Django Secret Key.
5. Initialize the database and launch:
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   python manage.py runserver
   ```

Enjoy the cinematic experience! 🍿🎬
