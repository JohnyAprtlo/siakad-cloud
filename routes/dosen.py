from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, User
from functools import wraps

dosen_bp = Blueprint('dosen', __name__, url_prefix='/dosen')

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role != 'admin':
            flash('Keamanan Sistem: Anda tidak memiliki akses ke halaman ini.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@dosen_bp.route('/')
@login_required
@admin_required
def index():
    search = request.args.get('search', '')
    
    query = User.query.filter_by(role='dosen')
    
    if search:
        query = query.filter(
            (User.nama.ilike(f'%{search}%')) |
            (User.username.ilike(f'%{search}%')) |
            (User.email.ilike(f'%{search}%'))
        )
        
    dosen_list = query.order_by(User.nama).all()
    
    return render_template('dosen/index.html', dosen_list=dosen_list, search=search)

@dosen_bp.route('/tambah', methods=['GET', 'POST'])
@login_required
@admin_required
def tambah():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        nama = request.form.get('nama', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        
        if User.query.filter_by(username=username).first():
            flash(f'Username {username} sudah terpakai!', 'danger')
            return redirect(url_for('dosen.tambah'))
            
        if User.query.filter_by(email=email).first():
            flash(f'Email {email} sudah terdaftar!', 'danger')
            return redirect(url_for('dosen.tambah'))
            
        dosen = User(
            username=username,
            nama=nama,
            email=email,
            role='dosen'
        )
        dosen.set_password(password)
        
        db.session.add(dosen)
        db.session.commit()
        flash(f'Dosen {nama} berhasil ditambahkan!', 'success')
        return redirect(url_for('dosen.index'))
        
    return render_template('dosen/tambah.html')

@dosen_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_required
def edit(id):
    dosen = User.query.filter_by(id=id, role='dosen').first_or_404()
    
    if request.method == 'POST':
        dosen.nama = request.form.get('nama', '').strip()
        dosen.email = request.form.get('email', '').strip()
        
        new_password = request.form.get('password', '')
        if new_password:
            dosen.set_password(new_password)
            
        db.session.commit()
        flash(f'Data dosen {dosen.nama} berhasil diperbarui!', 'success')
        return redirect(url_for('dosen.index'))
        
    return render_template('dosen/edit.html', dosen=dosen)

@dosen_bp.route('/hapus/<int:id>', methods=['POST'])
@login_required
@admin_required
def hapus(id):
    dosen = User.query.filter_by(id=id, role='dosen').first_or_404()
    
    # Optional: Cek apakah dosen mengajar matakuliah
    if dosen.matakuliah.count() > 0:
        flash(f'Dosen {dosen.nama} tidak dapat dihapus karena masih mengajar mata kuliah!', 'danger')
        return redirect(url_for('dosen.index'))
        
    nama = dosen.nama
    db.session.delete(dosen)
    db.session.commit()
    flash(f'Data dosen {nama} berhasil dihapus!', 'success')
    return redirect(url_for('dosen.index'))
