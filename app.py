import os
from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)

# ตั้งค่า Path ฐานข้อมูลให้ยืดหยุ่น
base_dir = os.path.abspath(os.path.dirname(__file__))
db_path = os.path.join(base_dir, 'flowers_store.db')

def get_db_connection():
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn

# สร้างตารางอัตโนมัติถ้ายังไม่มี (ป้องกัน Error: no such table)
def init_db():
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS Categories 
                    (CategoryID INTEGER PRIMARY KEY AUTOINCREMENT, CategoryName TEXT NOT NULL)''')
    conn.execute('''CREATE TABLE IF NOT EXISTS Flowers 
                    (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, 
                     price REAL NOT NULL, stock INTEGER NOT NULL, CategoryID INTEGER,
                     FOREIGN KEY (CategoryID) REFERENCES Categories (CategoryID))''')
    
    # เพิ่มหมวดหมู่ตัวอย่างถ้ายังไม่มีข้อมูล
    if not conn.execute('SELECT * FROM Categories').fetchone():
        conn.execute("INSERT INTO Categories (CategoryName) VALUES ('ไม้ประดับในร่ม'), ('ไม้ดอกกลางแจ้ง'), ('ช่อดอกไม้')")
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    conn = get_db_connection()
    flowers = conn.execute('''SELECT Flowers.*, Categories.CategoryName 
                              FROM Flowers JOIN Categories ON Flowers.CategoryID = Categories.CategoryID''').fetchall()
    categories = conn.execute('SELECT * FROM Categories').fetchall()
    conn.close()
    return render_template('index.html', flowers=flowers, categories=categories)

@app.route('/add_flower', methods=['POST'])
def add_flower():
    name, price, stock, cat_id = request.form['name'], request.form['price'], request.form['stock'], request.form['category_id']
    conn = get_db_connection()
    conn.execute('INSERT INTO Flowers (name, price, stock, CategoryID) VALUES (?, ?, ?, ?)', (name, price, stock, cat_id))
    conn.commit()
    conn.close()
    return redirect(url_for('index'))

@app.route('/edit_flower/<int:id>', methods=['POST'])
def edit_flower(id):
    name, price, stock, cat_id = request.form['name'], request.form['price'], request.form['stock'], request.form['category_id']
    conn = get_db_connection()
    conn.execute('UPDATE Flowers SET name=?, price=?, stock=?, CategoryID=? WHERE id=?', (name, price, stock, cat_id, id))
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