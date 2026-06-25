from flask import Blueprint, render_template
from flask_login import login_required, current_user
from models import db, Mahasiswa, MataKuliah, Nilai, User
from sqlalchemy import func

dashboard_bp = Blueprint('dashboard', __name__)

@dashboard_bp.route('/')
@dashboard_bp.route('/dashboard')
@login_required
def index():
    # Jika user adalah mahasiswa, arahkan ke dashboard khusus mahasiswa
    if current_user.role == 'mahasiswa':
        mahasiswa = current_user.mahasiswa
        # Ambil nilai semester terakhir (contoh)
        nilai_terbaru = []
        ipk = 0
        total_sks = 0
        if mahasiswa:
            nilai_all = Nilai.query.filter_by(mahasiswa_id=mahasiswa.id).all()
            nilai_terbaru = Nilai.query.filter_by(mahasiswa_id=mahasiswa.id).order_by(Nilai.created_at.desc()).limit(5).all()
            total_mutu = 0
            for n in nilai_all:
                total_sks += n.mata_kuliah.sks
                total_mutu += (n.nilai_mutu or 0) * n.mata_kuliah.sks
            ipk = round(total_mutu / total_sks, 2) if total_sks > 0 else 0
            
        return render_template('dashboard/mahasiswa.html', 
            mahasiswa=mahasiswa, 
            nilai_terbaru=nilai_terbaru,
            ipk=ipk,
            total_sks=total_sks
        )

    # Jika user adalah dosen, arahkan ke dashboard khusus dosen
    if current_user.role == 'dosen':
        matakuliah_diampu = MataKuliah.query.filter_by(dosen_id=current_user.id).all()
        total_mk_diampu = len(matakuliah_diampu)
        
        # Hitung total mahasiswa yang mengambil MK dosen ini
        total_mahasiswa_diajar = 0
        mk_ids = [mk.id for mk in matakuliah_diampu]
        if mk_ids:
            total_mahasiswa_diajar = db.session.query(Nilai.mahasiswa_id).filter(Nilai.matakuliah_id.in_(mk_ids)).distinct().count()
            
        # Ambil nilai terbaru yang diinput oleh dosen ini
        nilai_terbaru_dosen = Nilai.query.filter(Nilai.matakuliah_id.in_(mk_ids)).order_by(Nilai.created_at.desc()).limit(5).all() if mk_ids else []

        return render_template('dashboard/dosen.html',
            matakuliah_diampu=matakuliah_diampu,
            total_mk_diampu=total_mk_diampu,
            total_mahasiswa_diajar=total_mahasiswa_diajar,
            nilai_terbaru_dosen=nilai_terbaru_dosen
        )

    # Statistik utama untuk Admin
    total_mahasiswa = Mahasiswa.query.count()
    total_matakuliah = MataKuliah.query.count()
    total_dosen = User.query.filter_by(role='dosen').count()
    total_nilai = Nilai.query.count()

    # Rata-rata nilai keseluruhan
    avg_nilai = db.session.query(func.avg(Nilai.nilai_angka)).scalar()
    avg_nilai = round(avg_nilai, 2) if avg_nilai else 0

    # Distribusi nilai huruf
    distribusi_raw = db.session.query(
        Nilai.nilai_huruf, func.count(Nilai.id)
    ).group_by(Nilai.nilai_huruf).all()
    distribusi_nilai = {row[0]: row[1] for row in distribusi_raw}

    # Mahasiswa per jurusan
    jurusan_raw = db.session.query(
        Mahasiswa.jurusan, func.count(Mahasiswa.id)
    ).group_by(Mahasiswa.jurusan).all()
    jurusan_labels = [row[0] for row in jurusan_raw]
    jurusan_data = [row[1] for row in jurusan_raw]

    # Mahasiswa per angkatan
    angkatan_raw = db.session.query(
        Mahasiswa.angkatan, func.count(Mahasiswa.id)
    ).group_by(Mahasiswa.angkatan).order_by(Mahasiswa.angkatan).all()
    angkatan_labels = [str(row[0]) for row in angkatan_raw]
    angkatan_data = [row[1] for row in angkatan_raw]

    # Mahasiswa terbaru
    mahasiswa_terbaru = Mahasiswa.query.order_by(Mahasiswa.created_at.desc()).limit(5).all()

    # Nilai terbaru
    nilai_terbaru = Nilai.query.order_by(Nilai.created_at.desc()).limit(5).all()

    # Mahasiswa aktif vs tidak aktif
    mahasiswa_aktif = Mahasiswa.query.filter_by(status='Aktif').count()
    mahasiswa_nonaktif = total_mahasiswa - mahasiswa_aktif

    return render_template('dashboard/index.html',
        total_mahasiswa=total_mahasiswa,
        total_matakuliah=total_matakuliah,
        total_dosen=total_dosen,
        total_nilai=total_nilai,
        avg_nilai=avg_nilai,
        distribusi_nilai=distribusi_nilai,
        jurusan_labels=jurusan_labels,
        jurusan_data=jurusan_data,
        angkatan_labels=angkatan_labels,
        angkatan_data=angkatan_data,
        mahasiswa_terbaru=mahasiswa_terbaru,
        nilai_terbaru=nilai_terbaru,
        mahasiswa_aktif=mahasiswa_aktif,
        mahasiswa_nonaktif=mahasiswa_nonaktif
    )
