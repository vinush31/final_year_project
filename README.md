# final_year_project
# 🌱 Vision Transformer-Based Framework for Cross-Crop Plant Disease Detection

## 📌 Project Overview

This project is an AI-powered web application developed to detect plant diseases using a Vision Transformer (ViT) deep learning model.

Users can upload plant leaf images through a web interface, and the trained model analyzes the images to predict the corresponding disease class.

The application is developed using Python, Flask, PyTorch, and MySQL.

## ✨ Key Features

- Plant disease detection using deep learning.
- Vision Transformer (ViT) model for image classification.
- Image upload and prediction through a web interface.
- User registration and login.
- Database integration using MySQL.
- Admin dashboard for managing application data.

## 🛠️ Technologies Used

- **Programming Language:** Python
- **Deep Learning:** PyTorch, Vision Transformer (ViT), timm
- **Backend:** Flask
- **Frontend:** HTML, CSS, Bootstrap
- **Database:** MySQL
- **Image Processing:** Pillow
- **Development Tools:** VS Code, XAMPP

## 📂 Project Structure

```text
final_year_project/
│
├── app.py
├── plant_db.sql
├── requirements.txt
├── README.md
├── .gitignore
│
├── templates/
│   ├── login.html
│   ├── register.html
│   └── other HTML files
│
├── uploads/
├── instance/
├── data/
├── vit_plant_model.pth
└── myvenv/
```

**Note:** The trained model, dataset, virtual environment, and local application files are excluded from this GitHub repository.

## ⚙️ Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/vinush31/final_year_project.git
```

### 2. Navigate to the Project Folder

```bash
cd final_year_project
```

### 3. Create a Virtual Environment

```bash
python -m venv myvenv
```

### 4. Activate the Virtual Environment

For Windows:

```bash
myvenv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

## 🗄️ Database Configuration

1. Open XAMPP Control Panel.
2. Start Apache and MySQL.
3. Open phpMyAdmin.
4. Import the `plant_db.sql` file.
5. Ensure the database name is `plant_db`.

Database configuration:

```python
host = "localhost"
user = "root"
password = ""
database = "plant_db"
```

## 🧠 Trained Model Setup

The trained model file `vit_plant_model.pth` is not included in this repository because of its large file size.

Place the trained model file in the project root directory, alongside `app.py`, before running the application.

## 🚀 Run the Application

Execute the following command:

```bash
python app.py
```

Open your browser and visit:

```text
http://127.0.0.1:5000/
```

## 🔬 Model Architecture

The application follows this image classification workflow:

```text
Input Plant Leaf Image
          |
          v
Image Preprocessing
          |
          v
Patch Embedding
          |
          v
Vision Transformer
          |
          v
Classification Layer
          |
          v
Disease Prediction
```

### Supported Classes

- Blight
- Common Rust
- Gray Leaf Spot
- Healthy

## 🔮 Future Enhancements

- Support for additional crop varieties.
- Integration of explainable AI techniques.
- Mobile application development.
- Improved model accuracy and performance.
- Real-time plant disease monitoring.



