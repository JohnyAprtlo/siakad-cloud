from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from models import db, Nilai, Mahasiswa, MataKuliah
from functools import wraps

nilai_bp = Blueprint('nilai', __name__, url_prefix='/nilai')

def admin_or_dosen_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if current_user.role not in ['admin', 'dosen']:
            flash('Anda tidak memiliki akses ke halaman ini.', 'danger')
            return redirect(url_for('dashboard.index'))
        return f(*args, **kwargs)
    return decorated_function

@nilai_bp.route('/')
@login_required
def index():
    if current_user.role == 'mahasiswa':
        mahasiswa = current_user.mahasiswa
        if not mahasiswa:
            flash('Data mahasiswa Anda belum tertaut dengan akun ini.', 'warning')
            return redirect(url_for('dashboard.index'))
        nilai_list = Nilai.query.filter_by(mahasiswa_id=mahasiswa.id).all()
        return render_template('nilai/mahasiswa_view.html', nilai_list=nilai_list, mahasiswa=mahasiswa)
    else:
        tahun_akademik_filter = request.args.get('tahun_akademik', '')
        matakuliah_filter = request.args.get('matakuliah_id', type=int)

        query = Nilai.query

        if tahun_akademik_filter:
            query = query.filter_by(tahun_akademik=tahun_akademik_filter)
        if matakuliah_filter:
            query = query.filter_by(matakuliah_id=matakuliah_filter)

        nilai_list = query.order_by(Nilai.created_at.desc()).all()
        
        tahun_akademik_list = db.session.query(Nilai.tahun_akademik).distinct().all()
        tahun_akademik_list = [t[0] for t in tahun_akademik_list]
        matakuliah_list = MataKuliah.query.all()

        return render_template('nilai/index.html',
            nilai_list=nilai_list,
            tahun_akademik_list=tahun_akademik_list,
            matakuliah_list=matakuliah_list,
            tahun_akademik_filter=tahun_akademik_filter,
            matakuliah_filter=matakuliah_filter
        )

@nilai_bp.route('/tambah', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def tambah():
    if request.method == 'POST':
        mahasiswa_id = request.form.get('mahasiswa_id', type=int)
        matakuliah_id = request.form.get('matakuliah_id', type=int)
        nilai_angka = request.form.get('nilai_angka', type=float)
        semester = request.form.get('semester', type=int)
        tahun_akademik = request.form.get('tahun_akademik', '').strip()

        # Cek apakah nilai sudah ada
        existing_nilai = Nilai.query.filter_by(
            mahasiswa_id=mahasiswa_id,
            matakuliah_id=matakuliah_id,
            tahun_akademik=tahun_akademik
        ).first()

        if existing_nilai:
            flash('Nilai untuk mahasiswa ini pada mata kuliah dan tahun akademik tersebut sudah ada!', 'danger')
            return redirect(url_for('nilai.tambah'))

        nilai = Nilai(
            mahasiswa_id=mahasiswa_id, matakuliah_id=matakuliah_id,
            nilai_angka=nilai_angka, semester=semester,
            tahun_akademik=tahun_akademik
        )
        nilai.set_nilai_huruf()
        
        db.session.add(nilai)
        db.session.commit()
        flash('Nilai berhasil ditambahkan!', 'success')
        return redirect(url_for('nilai.index'))

    mahasiswa_list = Mahasiswa.query.filter_by(status='Aktif').all()
    matakuliah_list = MataKuliah.query.all()
    return render_template('nilai/tambah.html', mahasiswa_list=mahasiswa_list, matakuliah_list=matakuliah_list)

@nilai_bp.route('/edit/<int:id>', methods=['GET', 'POST'])
@login_required
@admin_or_dosen_required
def edit(id):
    if current_user.role == 'dosen':
        flash('Keamanan Sistem: Dosen tidak diizinkan mengubah nilai yang sudah permanen tersimpan. Hubungi Administrator.', 'danger')
        return redirect(url_for('nilai.index'))

    nilai = Nilai.query.get_or_404(id)

    if request.method == 'POST':
        nilai.nilai_angka = request.form.get('nilai_angka', type=float)
        nilai.set_nilai_huruf()
        
        db.session.commit()
        flash('Nilai berhasil diperbarui!', 'success')
        return redirect(url_for('nilai.index'))

    return render_template('nilai/edit.html', nilai=nilai)

@nilai_bp.route('/hapus/<int:id>', methods=['POST'])
@login_required
@admin_or_dosen_required
def hapus(id):
    if current_user.role == 'dosen':
        flash('Keamanan Sistem: Dosen tidak diizinkan menghapus nilai. Hubungi Administrator.', 'danger')
        return redirect(url_for('nilai.index'))

    nilai = Nilai.query.get_or_404(id)
    db.session.delete(nilai)
    db.session.commit()
    flash('Data nilai berhasil dihapus!', 'success')
    return redirect(url_for('nilai.index'))
