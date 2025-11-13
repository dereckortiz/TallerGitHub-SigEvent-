from flask import Flask, render_template, request, redirect, url_for, session, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import os

app = Flask(__name__)
app.config['SECRET_KEY'] = 'prolimsol_secret_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///prolimsol.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelos de la base de datos
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(100), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)
    nombres = db.Column(db.String(100), nullable=False)
    apellidos = db.Column(db.String(100), nullable=False)
    edad = db.Column(db.Integer, nullable=False)
    direccion = db.Column(db.String(200), nullable=False)
    telefono = db.Column(db.String(20), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Producto(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(100), nullable=False)
    precio = db.Column(db.Float, nullable=False)
    descripcion = db.Column(db.Text, nullable=False)
    imagen = db.Column(db.String(200), default='default.jpg')
    fecha_vencimiento = db.Column(db.Date, nullable=False)
    cantidad = db.Column(db.Integer, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

# Crear tablas
with app.app_context():
    db.create_all()
    
    # Crear usuario admin por defecto si no existe
    admin_user = User.query.filter_by(email='admin@prolimsol.com').first()
    if not admin_user:
        admin_user = User(
            email='admin@prolimsol.com',
            password=generate_password_hash('admin123'),
            nombres='Administrador',
            apellidos='Prolimsol',
            edad=30,
            direccion='Dirección Admin',
            telefono='123456789',
            is_admin=True
        )
        db.session.add(admin_user)
        db.session.commit()

# Rutas de la aplicación
@app.route('/')
def home():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    productos = Producto.query.all()
    return render_template('index.html', productos=productos)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        
        user = User.query.filter_by(email=email).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            session['user_email'] = user.email
            session['is_admin'] = user.is_admin
            flash('Inicio de sesión exitoso', 'success')
            return redirect(url_for('home'))
        else:
            flash('Correo o contraseña incorrectos', 'error')
    
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        # Datos personales
        nombres = request.form['nombres']
        apellidos = request.form['apellidos']
        edad = int(request.form['edad'])
        direccion = request.form['direccion']
        telefono = request.form['telefono']
        
        # Credenciales
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validaciones
        if password != confirm_password:
            flash('Las contraseñas no coinciden', 'error')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('El correo ya está registrado', 'error')
            return render_template('register.html')
        
        # Crear usuario
        hashed_password = generate_password_hash(password)
        new_user = User(
            email=email,
            password=hashed_password,
            nombres=nombres,
            apellidos=apellidos,
            edad=edad,
            direccion=direccion,
            telefono=telefono
        )
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('Registro exitoso. Ahora puedes iniciar sesión', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/admin')
def admin():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Acceso denegado. Se requieren permisos de administrador', 'error')
        return redirect(url_for('home'))
    
    productos = Producto.query.all()
    return render_template('admin.html', productos=productos)

@app.route('/add_product', methods=['POST'])
def add_product():
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Acceso denegado', 'error')
        return redirect(url_for('home'))
    
    nombre = request.form['nombre']
    precio = float(request.form['precio'])
    descripcion = request.form['descripcion']
    fecha_vencimiento = datetime.strptime(request.form['fecha_vencimiento'], '%Y-%m-%d').date()
    cantidad = int(request.form['cantidad'])
    
    nuevo_producto = Producto(
        nombre=nombre,
        precio=precio,
        descripcion=descripcion,
        fecha_vencimiento=fecha_vencimiento,
        cantidad=cantidad
    )
    
    db.session.add(nuevo_producto)
    db.session.commit()
    
    flash('Producto agregado exitosamente', 'success')
    return redirect(url_for('admin'))

@app.route('/delete_product/<int:product_id>')
def delete_product(product_id):
    if 'user_id' not in session or not session.get('is_admin'):
        flash('Acceso denegado', 'error')
        return redirect(url_for('home'))
    
    producto = Producto.query.get_or_404(product_id)
    db.session.delete(producto)
    db.session.commit()
    
    flash('Producto eliminado exitosamente', 'success')
    return redirect(url_for('admin'))

@app.route('/logout')
def logout():
    session.clear()
    flash('Sesión cerrada exitosamente', 'success')
    return redirect(url_for('login'))

if __name__ == '__main__':
    app.run(debug=True)