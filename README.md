## Como rodar o app

Suba a API antes (ela precisa estar na porta 8000).

```bash
cd frontend
flutter pub get
flutter run -d chrome



Terminal 1
cd C:\Users\Luiz\ProgramWeb3---Encontro-3\backend
poetry run alembic upgrade head
poetry run uvicorn app.main:app --reload



Terminal 2
cd C:\Users\Luiz\ProgramWeb3---Encontro-3\frontend
flutter run -d web-server --web-port 5555




