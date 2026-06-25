from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    nama = db.Column(db.String(150), nullable=False)
    role = db.Column(db.String(20), nullable=False, default='mahasiswa')  # admin, dosen, mahasiswa
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)

    mahasiswa = db.relationship('Mahasiswa', backref='user', uselist=False)
    matakuliah = db.relationship('MataKuliah', backref='dosen', lazy='dynamic')

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f'<User {self.username}>'


class Mahasiswa(db.Model):
    __tablename__ = 'mahasiswa'
    id = db.Column(db.Integer, primary_key=True)
    nim = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(150), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    jurusan = db.Column(db.String(100), nullable=False)
    program_studi = db.Column(db.String(100), nullable=False)
    angkatan = db.Column(db.Integer, nullable=False)
    jenis_kelamin = db.Column(db.String(10), nullable=False)
    alamat = db.Column(db.Text)
    no_hp = db.Column(db.String(20))
    status = db.Column(db.String(20), default='Aktif')
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    nilai = db.relationship('Nilai', backref='mahasiswa', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<Mahasiswa {self.nim}>'


class MataKuliah(db.Model):
    __tablename__ = 'mata_kuliah'
    id = db.Column(db.Integer, primary_key=True)
    kode = db.Column(db.String(20), unique=True, nullable=False)
    nama = db.Column(db.String(150), nullable=False)
    sks = db.Column(db.Integer, nullable=False)
    semester = db.Column(db.Integer, nullable=False)
    jurusan = db.Column(db.String(100), nullable=False)
    deskripsi = db.Column(db.Text)
    dosen_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    nilai = db.relationship('Nilai', backref='mata_kuliah', lazy='dynamic', cascade='all, delete-orphan')

    def __repr__(self):
        return f'<MataKuliah {self.kode}>'


class Nilai(db.Model):
    __tablename__ = 'nilai'
    id = db.Column(db.Integer, primary_key=True)
    mahasiswa_id = db.Column(db.Integer, db.ForeignKey('mahasiswa.id'), nullable=False)
    matakuliah_id = db.Column(db.Integer, db.ForeignKey('mata_kuliah.id'), nullable=False)
    nilai_angka = db.Column(db.Float, nullable=False)
    nilai_huruf = db.Column(db.String(5))
    nilai_mutu = db.Column(db.Float)
    semester = db.Column(db.Integer, nullable=False)
    tahun_akademik = db.Column(db.String(20), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    __table_args__ = (
        db.UniqueConstraint('mahasiswa_id', 'matakuliah_id', 'tahun_akademik', name='unique_nilai'),
    )

    def set_nilai_huruf(self):
        if self.nilai_angka >= 85:
            self.nilai_huruf = 'A'
            self.nilai_mutu = 4.0
        elif self.nilai_angka >= 80:
            self.nilai_huruf = 'A-'
            self.nilai_mutu = 3.7
        elif self.nilai_angka >= 75:
            self.nilai_huruf = 'B+'
            self.nilai_mutu = 3.3
        elif self.nilai_angka >= 70:
            self.nilai_huruf = 'B'
            self.nilai_mutu = 3.0
        elif self.nilai_angka >= 65:
            self.nilai_huruf = 'B-'
            self.nilai_mutu = 2.7
        elif self.nilai_angka >= 60:
            self.nilai_huruf = 'C+'
            self.nilai_mutu = 2.3
        elif self.nilai_angka >= 55:
            self.nilai_huruf = 'C'
            self.nilai_mutu = 2.0
        elif self.nilai_angka >= 50:
            self.nilai_huruf = 'C-'
            self.nilai_mutu = 1.7
        elif self.nilai_angka >= 40:
            self.nilai_huruf = 'D'
            self.nilai_mutu = 1.0
        else:
            self.nilai_huruf = 'E'
            self.nilai_mutu = 0.0

    def __repr__(self):
        return f'<Nilai {self.mahasiswa_id} - {self.matakuliah_id}>'
