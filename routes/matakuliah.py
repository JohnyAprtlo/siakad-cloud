from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, MataKuliah, User
from functools import wraps

matakuliah_bp = Blueprint('matakuliah', __name__, url_prefix='/matakuliah')

def admin_or_dosen_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role not in ['admin', 'dosen']:
            flash('Anda tidak memiliki akses ke halaman ini.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@matakuliah_bp.route('/')
@login_required
def index():
    search = request.args.get('search', '')
    semester_filter = request.args.get('semester', type=int)

    query = MataKuliah.query

    if search:
        query = query.filter(
            (MataKuliah.nama.ilike(f'%{search}%')) |
            (MataKuliah.kode.ilike(f'%{search}%'))
        )
    if semester_filter:
        query = query.filter_by(semester=semester_filter)

    matakuliah_list = query.order_by(MataKuliah.semester, MataKuliah.nama).all()
    semester_list = db.session.query(MataKuliah.semester).distinct().order_by(MataKuliah.semester).all()
    semester_list = [s[0] for s in semester_list]

    return render_template('matakuliah/index.html',
        matakuliah_list=matakuliah_list,
        semester_list=semester_list,
        search=search,
        semester_filter=semester_filter
    )

@matakuliah_bp.route('/tambah', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def tambah():
    if request.method == 'POST':
        kode = request.form.get('kode', '').strip()
        nama = request.form.get('nama', '').strip()
        sks = request.form.get('sks', type=int)
        semester = request.form.get('semester', type=int)
        jurusan = request.form.get('jurusan', '').strip()
        deskripsi = request.form.get('deskripsi', '').strip()
        dosen_id = request.form.get('dosen_id', type=int)

        if MataKuliah.query.filter_by(kode=kode).first():
            flash(f'Kode MK {kode} sudah terdaftar!', 'danger')
            return redirect(url_for('matakuliah.tambah'))

        matakuliah = MataKuliah(
            kode=kode, nama=nama, sks=sks, semester=semester,
            jurusan=jurusan, deskripsi=deskripsi, dosen_id=dosen_id
        )
        db.session.add(matakuliah)
        db.session.commit()
        flash(f'Mata Kuliah {nama} berhasil ditambahkan!', 'success')
        return redirect(url_for('matakuliah.index'))

    dosen_list = User.query.filter_by(role='dosen').all()
    return render_template('matakuliah/tambah.html', dosen_list=dosen_list)

@matakuliah_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def edit(id):
    matakuliah = MataKuliah.query.get_or_404(id)

    if request.method == 'POST':
        matakuliah.kode = request.form.get('kode', '').strip()
        matakuliah.nama = request.form.get('nama', '').strip()
        matakuliah.sks = request.form.get('sks', type=int)
        matakuliah.semester = request.form.get('semester', type=int)
        matakuliah.jurusan = request.form.get('jurusan', '').strip()
        matakuliah.deskripsi = request.form.get('deskripsi', '').strip()
        matakuliah.dosen_id = request.form.get('dosen_id', type=int)

        db.session.commit()
        flash(f'Mata Kuliah {matakuliah.nama} berhasil diperbarui!', 'success')
        return redirect(url_for('matakuliah.index'))

    dosen_list = User.query.filter_by(role='dosen').all()
    return render_template('matakuliah/edit.html', matakuliah=matakuliah, dosen_list=dosen_list)

@matakuliah_bp.route('/detail/<int:id>')
@login_required
def detail(id):
    matakuliah = MataKuliah.query.get_or_404(id)
    nilai_list = matakuliah.nilai.all()
    return render_template('matakuliah/detail.html', matakuliah=matakuliah, nilai_list=nilai_list)

@matakuliah_bp.route('/hapus/<int:id>', methods=['POST'])
@login_required
@admin_or_dosen_required
def hapus(id):
    matakuliah = MataKuliah.query.get_or_404(id)
    nama = matakuliah.nama
    db.session.delete(matakuliah)
    db.session.commit()
    flash(f'Mata Kuliah {nama} berhasil dihapus!', 'success')
    return redirect(url_for('matakuliah.index'))
