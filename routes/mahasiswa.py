from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Mahasiswa, User
from functools import wraps

mahasiswa_bp = Blueprint('mahasiswa', __name__, url_prefix='/mahasiswa')

def admin_or_dosen_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role not in ['admin', 'dosen']:
            flash('Anda tidak memiliki akses ke halaman ini.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@mahasiswa_bp.route('/')
@login_required
def index():
    search = request.args.get('search', '')
    jurusan_filter = request.args.get('jurusan', '')
    status_filter = request.args.get('status', '')

    query = Mahasiswa.query

    if search:
        query = query.filter(
            (Mahasiswa.nama.ilike(f'%{search}%')) |
            (Mahasiswa.nim.ilike(f'%{search}%')) |
            (Mahasiswa.email.ilike(f'%{search}%'))
        )
    if jurusan_filter:
        query = query.filter_by(jurusan=jurusan_filter)
    if status_filter:
        query = query.filter_by(status=status_filter)

    mahasiswa_list = query.order_by(Mahasiswa.nama).all()
    jurusan_list = db.session.query(Mahasiswa.jurusan).distinct().all()
    jurusan_list = [j[0] for j in jurusan_list]

    return render_template('mahasiswa/index.html',
        mahasiswa_list=mahasiswa_list,
        jurusan_list=jurusan_list,
        search=search,
        jurusan_filter=jurusan_filter,
        status_filter=status_filter
    )

@mahasiswa_bp.route('/tambah', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def tambah():
    if request.method == 'POST':
        nim = request.form.get('nim', '').strip()
        nama = request.form.get('nama', '').strip()
        email = request.form.get('email', '').strip()
        jurusan = request.form.get('jurusan', '').strip()
        program_studi = request.form.get('program_studi', '').strip()
        angkatan = request.form.get('angkatan', '')
        jenis_kelamin = request.form.get('jenis_kelamin', '')
        alamat = request.form.get('alamat', '').strip()
        no_hp = request.form.get('no_hp', '').strip()
        status = request.form.get('status', 'Aktif')

        if Mahasiswa.query.filter_by(nim=nim).first():
            flash(f'NIM {nim} sudah terdaftar!', 'danger')
            return render_template('mahasiswa/tambah.html')

        if Mahasiswa.query.filter_by(email=email).first():
            flash(f'Email {email} sudah terdaftar!', 'danger')
            return render_template('mahasiswa/tambah.html')

        # Buat akun User untuk Mahasiswa ini agar bisa login
        user = User(
            username=nim,  # Username menggunakan NIM
            email=email,
            nama=nama,
            role='mahasiswa'
        )
        user.set_password(nim)  # Default password adalah NIM
        db.session.add(user)
        db.session.flush() # Untuk mendapatkan user.id

        mahasiswa = Mahasiswa(
            nim=nim, nama=nama, email=email,
            jurusan=jurusan, program_studi=program_studi,
            angkatan=int(angkatan), jenis_kelamin=jenis_kelamin,
            alamat=alamat, no_hp=no_hp, status=status,
            user_id=user.id
        )
        db.session.add(mahasiswa)
        db.session.commit()
        flash(f'Mahasiswa {nama} berhasil ditambahkan! Akun login telah dibuat dengan Username: {nim} & Password: {nim}', 'success')
        return redirect(url_for('mahasiswa.index'))

    return render_template('mahasiswa/tambah.html')

@mahasiswa_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def edit(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)

    if request.method == 'POST':
        mahasiswa.nim = request.form.get('nim', '').strip()
        mahasiswa.nama = request.form.get('nama', '').strip()
        mahasiswa.email = request.form.get('email', '').strip()
        mahasiswa.jurusan = request.form.get('jurusan', '').strip()
        mahasiswa.program_studi = request.form.get('program_studi', '').strip()
        mahasiswa.angkatan = int(request.form.get('angkatan', 0))
        mahasiswa.jenis_kelamin = request.form.get('jenis_kelamin', '')
        mahasiswa.alamat = request.form.get('alamat', '').strip()
        mahasiswa.no_hp = request.form.get('no_hp', '').strip()
        mahasiswa.status = request.form.get('status', 'Aktif')

        db.session.commit()
        flash(f'Data mahasiswa {mahasiswa.nama} berhasil diperbarui!', 'success')
        return redirect(url_for('mahasiswa.index'))

    return render_template('mahasiswa/edit.html', mahasiswa=mahasiswa)

@mahasiswa_bp.route('/detail/<int:id>')
@login_required
def detail(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)
    nilai_list = mahasiswa.nilai.all()

    # Hitung IPK
    total_sks = 0
    total_mutu = 0
    for n in nilai_list:
        total_sks += n.mata_kuliah.sks
        total_mutu += (n.nilai_mutu or 0) * n.mata_kuliah.sks
    ipk = round(total_mutu / total_sks, 2) if total_sks > 0 else 0

    return render_template('mahasiswa/detail.html',
        mahasiswa=mahasiswa,
        nilai_list=nilai_list,
        ipk=ipk,
        total_sks=total_sks
    )

@mahasiswa_bp.route('/hapus/<int:id>', methods=['POST'])
@login_required
@admin_or_dosen_required
def hapus(id):
    mahasiswa = Mahasiswa.query.get_or_404(id)
    nama = mahasiswa.nama
    db.session.delete(mahasiswa)
    db.session.commit()
    flash(f'Data mahasiswa {nama} berhasil dihapus!', 'success')
    return redirect(url_for('mahasiswa.index'))
