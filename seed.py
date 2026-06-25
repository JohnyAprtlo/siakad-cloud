from models import db, User
from werkzeug.security import generate_password_hash

def seed_users(app):
    with app.app_context():
        # Cek apakah admin sudah ada
        admin = User.query.filter_by(username='admin').first()
        if not admin:
            admin = User(
                username='admin',
                email='admin@akademik.com',
                nama='Administrator Sistem',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            print("Admin user created: admin / admin123")
            
        # Cek dosen
        dosen = User.query.filter_by(username='dosen1').first()
        if not dosen:
            dosen = User(
                username='dosen1',
                email='dosen1@akademik.com',
                nama='Dr. Budi Santoso',
                role='dosen'
            )
            dosen.set_password('dosen123')
            db.session.add(dosen)
            print("Dosen user created: dosen1 / dosen123")

        # Cek Mahasiswa Zulfikar
        from models import Mahasiswa
        mhs_user = User.query.filter_by(username='14012300166').first()
        if not mhs_user:
            mhs_user = User(
                username='14012300166',
                email='zulfikar@akademik.com',
                nama='Zulfikar ainul malik',
                role='mahasiswa'
            )
            mhs_user.set_password('14012300166')
            db.session.add(mhs_user)
            db.session.flush()

            mhs_data = Mahasiswa(
                nim='14012300166',
                nama='Zulfikar ainul malik',
                email='zulfikar@akademik.com',
                jurusan='Teknik Informatika',
                program_studi='S1 Teknik Informatika',
                angkatan=2023,
                jenis_kelamin='Laki-laki',
                status='Aktif',
                user_id=mhs_user.id
            )
            db.session.add(mhs_data)
            print("Mahasiswa user created: Zulfikar (14012300166)")

        db.session.commit()

if __name__ == '__main__':
    from app import create_app
    app = create_app()
    seed_users(app)
