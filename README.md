# Sistema de Gestão de Clínica — Django

Sistema web para gerenciar uma clínica: **pacientes, médicos/especialidades e consultas com agendamento**, com regras de conflito de horário, autenticação, Django Admin e API REST.

Projeto 2 do guia *Projetos Open Source para Faculdade* — feito para ser um projeto de software de faculdade, pronto para o GitHub.

## Tecnologias

- **Python 3.12 + Django 5.2** — ORM, Admin, autenticação e templates
- **Django REST Framework** — API REST de consultas, pacientes e médicos
- **SQLite** — banco local, sem servidor externo
- **Bootstrap 5 (CDN)** — interface web responsiva
- **pytest do Django** (`manage.py test`) — testes automatizados

## Regras de negócio

- Não permite agendar consulta **no passado**;
- Não permite agendar consulta com o **médico em horário conflitante**;
- Não permite **duas consultas do mesmo paciente no mesmo horário**;
- **Cancelamento** muda o status para `cancelada` sem apagar o registro — e o horário volta a ficar livre;
- Só usuário logado agenda, cadastra e cancela.

## Como rodar localmente

```bash
# 1. Criar e ativar o ambiente virtual
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate

# 2. Instalar dependências
pip install -r requirements.txt

# 3. (Opcional) configurar variáveis de ambiente
cp .env.example .env

# 4. Criar o banco e o usuário admin
python manage.py migrate
python manage.py createsuperuser

# 5. (Opcional) dados de exemplo: 2 especialidades, 2 médicos, 3 pacientes
python manage.py seed

# 6. Subir o servidor
python manage.py runserver
```

Acesse:

- **Página inicial:** http://127.0.0.1:8000/
- **Login:** http://127.0.0.1:8000/login/
- **Admin:** http://127.0.0.1:8000/admin/
- **API (login obrigatório):** http://127.0.0.1:8000/api/consultas/

### Com Docker

```bash
docker compose up --build
```

## Páginas e endpoints principais

| Rota | Descrição | Auth |
| ---- | --------- | ---- |
| `GET /` | Painel inicial com contagens e próximas consultas | — |
| `GET /consultas/` | Listar consultas (filtro `?status=`) | Login |
| `GET /consultas/nova/` | Agendar consulta | Login |
| `POST /consultas/<id>/cancelar/` | Cancelar consulta | Login |
| `GET /pacientes/` e `/pacientes/novo/` | Listar / cadastrar paciente | Login |
| `GET /medicos/` e `/medicos/novo/` | Listar / cadastrar médico | Login |
| `GET /admin/` | Django Admin (list_display, busca e filtros) | Login |
| `GET /api/consultas/` | API REST: listar consultas | Login |
| `POST /api/consultas/` | API REST: criar consulta | Login |
| `GET /api/pacientes/`, `/api/medicos/` | API REST: listar (somente leitura) | Login |

## Testes

```bash
python manage.py test -v 2
```

Os testes cobrem: agendamento válido, conflito de horário do médico, conflito do paciente, agendamento no passado, fim antes do início, cancelamento sem apagar o registro, liberação do horário após cancelamento, e as views/API (página inicial pública, consultas exigindo login, API exigindo login e retornando a lista).

## Estrutura do projeto

```
02-django-clinica-gestao/
├── config/                  # Configurações do projeto Django (settings, urls)
├── clinica/                 # App principal
│   ├── models.py            # Paciente, Especialidade, Medico, Consulta (+ regras)
│   ├── views.py             # Views web (painel, listas, agendamento, cancelamento)
│   ├── api_views.py         # API REST (DRF)
│   ├── serializers.py       # Serializers da API
│   ├── forms.py             # Formulários com Bootstrap
│   ├── admin.py             # Django Admin
│   ├── urls.py / api_urls.py
│   ├── tests.py             # Testes do Django
│   └── management/commands/seed.py   # Dados de exemplo
├── templates/               # Templates (base, home, consultas, pacientes, médicos, login)
├── requirements.txt
├── Dockerfile / docker-compose.yml
├── .github/workflows/ci.yml
└── LICENSE (MIT)
```

## Licença

MIT — ver `LICENSE`.
