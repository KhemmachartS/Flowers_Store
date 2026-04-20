import os
import sqlite3
from flask import Flask, render_template, request, redirect, url_for

app = Flask(__name__)

# 1. การตั้งค่า Path สำหรับ PythonAnywhere
# ใช้ os.path.join ร่วมกับ Path ที่คุณแจ้งมา เพื่อให้หาไฟล์ .db เจอแน่นอน
project_home = '/home/Khemmachart/Flowers_Store'
db_path = os.path.join(project_home, 'flowers_store.db')

def get_db_connection():
    # เชื่อมต่อฐานข้อมูลโดยใช้ Full Path
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# 2. ระบบสร้างฐานข้อมูลและตารางอัตโนมัติ (ป้องกัน Error: no such table)
def init_db():
    if not os.path.exists(db_path):
        conn = get_db_connection()
        # สร้างตาราง Categories
        conn.execute('''
            CREATE TABLE IF NOT EXISTS Categories (
                CategoryID INTEGER PRIMARY KEY AUTOINCREMENT,
                CategoryName TEXT NOT NULL
            )
        ''')
        # สร้างตาราง Flowers
        conn.execute('''
            CREATE TABLE IF NOT EXISTS Flowers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL,
                CategoryID INTEGER,
                FOREIGN KEY (CategoryID) REFERENCES Categories (CategoryID)
            )
        ''')
        # เพิ่มข้อมูลเริ่มต้น
        conn.execute("INSERT INTO Categories (CategoryName) VALUES ('ไม้ประดับ'), ('ไม้ดอก')")
        conn.commit()
        conn.close()

# เรียกใช้งานทันทีเมื่อเริ่มโปรแกรม
init_db()

@app.route('/')
def index():
    conn = get_db_connection()
    flowers = conn.execute('''
        SELECT Flowers.*, Categories.CategoryName 
        FROM Flowers 
        JOIN Categories ON Flowers.CategoryID = Categories.CategoryID
    ''').fetchall()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers, categories=categories)

@app.route('/add_flower', methods=['POST'])
def add_flower():
    name = request.form['name']
    price = request.form['price']
    stock = request.form['stock']
    cat_id = request.form['category_id']
    conn = get_db_connection()
    conn.execute('INSERT INTO Flowers (name, price, stock, CategoryID) VALUES (?, ?, ?, ?)',
                (name, price, stock, cat_id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/edit_flower/<int:id>', methods=['POST'])
def edit_flower(id):
    name = request.form['name']
    price = request.form['price']
    stock = request.form['stock']
    cat_id = request.form['category_id']
    conn = get_db_connection()
    conn.execute('''
        UPDATE Flowers 
        SET name = ?, price = ?, stock = ?, CategoryID = ? 
        WHERE id = ?
    ''', (name, price, stock, cat_id, id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/delete_flower/<int:id>')
def delete_flower(id):
    conn = get_db_connection()
    conn.execute('DELETE FROM Flowers WHERE id = ?', (id,))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)