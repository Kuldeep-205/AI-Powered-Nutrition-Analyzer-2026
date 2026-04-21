# 🥗 AI Nutrition Analyzer

AI Nutrition Analyzer is an intelligent web application that analyzes food images and provides detailed nutritional insights including calorie estimation. It leverages AI to help users make better dietary decisions.

---

## 🚀 Features

* 📸 Upload food images for analysis
* 🤖 AI-powered food recognition
* 🔥 Calorie estimation and nutritional breakdown
* 📊 Displays key nutrients (Protein, Carbs, Fats)
* ⚡ Fast and interactive user interface
* 📱 Simple and user-friendly design

---

## 🛠️ Tech Stack

* **Frontend:** Python Streamlit, HTML, CSS, JavaScript
* **Backend:**  Python, Flask
* **AI Integration:** OpenAI API / Image Analysis API
* **Environment Management:** `.env`

---

## 📁 Project Structure

```bash
AI-Nutrition-Analyzer/
│── src/
│   ├── pages/        # Application pages (Home, Upload, Result)
│   ├── components/   # Reusable UI components
│   ├── assets/       # Static files
│   └── app.py        # Main application
│
│── public/           # Public assets
│── package.json      # Dependencies
│── README.md         # Documentation
```

---

## ⚙️ Installation & Setup

1. Clone the repository:

```bash
https://github.com/Kuldeep-205/AI-Powered-Nutrition-Analyzer-2026.git
cd AI-Nutrition-Analyzer
```

2. Create and activate a virtual environment:
    ```sh
    python -m venv venv
    source venv/bin/activate  # On Windows, use `venv\Scripts\activate`
    ```

3. Install the required dependencies:
    ```sh
    pip install -r requirements.txt
    ```

4. Create a `.env` file in the project root directory and add your Groq API key:
    ```env
    GROQ_API_KEY=your_api_key_here
    ```

## Usage

1. Run the Streamlit application:
    ```sh
    streamlit run app.py
    ```

2. Open your web browser and navigate to `http://localhost:8501`.

3. Upload a food image using the sidebar and click "Analyze Meal 🍽️" to get the nutritional analysis.

4. Download the generated PDF report or clear the analysis to start over.

## Project Structure

- `app.py`: Main application file containing the Streamlit interface and utility functions.
- `requirements.txt`: List of dependencies required for the project.
- `.env`: Environment file to store sensitive information like API keys.

## Contributing

Contributions are welcome! Please fork the repository and create a pull request with your changes.

---

## ▶️ Usage

1. Open the application in your browser
2. Upload a food image 🍽️
3. AI analyzes the image
4. View nutritional information instantly

---

## 🎯 Future Improvements

* 🧾 Meal history tracking
* 🥗 Personalized diet recommendations
* 🌐 Multi-language support
* 📱 Improved mobile responsiveness

---

## 🤝 Contributing

Contributions are welcome!
Feel free to fork the repository and submit a pull request.

---

## 📄 License

This project is for educational purposes.

---

## 👨‍💻 Author

**Kuldeep Parmar**
**Mohit Rajput**
**Moumita Maity**

---

## 🌟 Acknowledgment

Inspired by the original **Smart Diet Analyzer** project and enhanced with a modern web-based approach.

---

⭐ If you like this project, don’t forget to star the repo!
