-- Snapshot do schema usado pelo projeto Django (MySQL 8+).
-- Escolha uma forma de criar o schema:
--   1. importar este arquivo e nao executar migrate sobre as tabelas criadas; ou
--   2. criar apenas o banco e executar `python manage.py migrate`.
-- As migrations do projeto sao a fonte oficial do schema.

CREATE DATABASE IF NOT EXISTS talentify
    CHARACTER SET utf8mb4
    COLLATE utf8mb4_unicode_ci;

USE talentify;

-- Tabelas padrao do Django usadas por admin, autenticacao e sessoes.
CREATE TABLE django_content_type (
    id INT NOT NULL AUTO_INCREMENT,
    app_label VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_content_type_app_model (app_label, model)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_permission (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(255) NOT NULL,
    content_type_id INT NOT NULL,
    codename VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_permission_content_codename (content_type_id, codename),
    CONSTRAINT fk_permission_content_type
        FOREIGN KEY (content_type_id) REFERENCES django_content_type (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_group (
    id INT NOT NULL AUTO_INCREMENT,
    name VARCHAR(150) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_auth_group_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_user (
    id INT NOT NULL AUTO_INCREMENT,
    password VARCHAR(128) NOT NULL,
    last_login DATETIME(6) NULL,
    is_superuser TINYINT(1) NOT NULL,
    username VARCHAR(150) NOT NULL,
    first_name VARCHAR(150) NOT NULL,
    last_name VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_staff TINYINT(1) NOT NULL,
    is_active TINYINT(1) NOT NULL,
    date_joined DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_auth_user_username (username)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_group_permissions (
    id INT NOT NULL AUTO_INCREMENT,
    group_id INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_group_permission (group_id, permission_id),
    CONSTRAINT fk_group_permission_group
        FOREIGN KEY (group_id) REFERENCES auth_group (id),
    CONSTRAINT fk_group_permission_permission
        FOREIGN KEY (permission_id) REFERENCES auth_permission (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_user_groups (
    id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    group_id INT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_group (user_id, group_id),
    CONSTRAINT fk_user_group_user
        FOREIGN KEY (user_id) REFERENCES auth_user (id),
    CONSTRAINT fk_user_group_group
        FOREIGN KEY (group_id) REFERENCES auth_group (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE auth_user_user_permissions (
    id INT NOT NULL AUTO_INCREMENT,
    user_id INT NOT NULL,
    permission_id INT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_user_permission (user_id, permission_id),
    CONSTRAINT fk_user_permission_user
        FOREIGN KEY (user_id) REFERENCES auth_user (id),
    CONSTRAINT fk_user_permission_permission
        FOREIGN KEY (permission_id) REFERENCES auth_permission (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE django_admin_log (
    id INT NOT NULL AUTO_INCREMENT,
    action_time DATETIME(6) NOT NULL,
    user_id INT NOT NULL,
    content_type_id INT NULL,
    object_id LONGTEXT NULL,
    object_repr VARCHAR(200) NOT NULL,
    action_flag SMALLINT UNSIGNED NOT NULL,
    change_message LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CHECK (action_flag >= 0),
    CONSTRAINT fk_admin_log_user
        FOREIGN KEY (user_id) REFERENCES auth_user (id),
    CONSTRAINT fk_admin_log_content_type
        FOREIGN KEY (content_type_id) REFERENCES django_content_type (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE django_session (
    session_key VARCHAR(40) NOT NULL,
    session_data LONGTEXT NOT NULL,
    expire_date DATETIME(6) NOT NULL,
    PRIMARY KEY (session_key),
    KEY idx_session_expire_date (expire_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE django_migrations (
    id BIGINT NOT NULL AUTO_INCREMENT,
    app VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    applied DATETIME(6) NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo login.
CREATE TABLE login_login (
    id BIGINT NOT NULL AUTO_INCREMENT,
    username VARCHAR(150) NOT NULL,
    password VARCHAR(128) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_active TINYINT(1) NOT NULL,
    date_joined DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_login_username (username),
    UNIQUE KEY uk_login_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE login_cadastrarusuario (
    id BIGINT NOT NULL AUTO_INCREMENT,
    username VARCHAR(150) NOT NULL,
    password VARCHAR(128) NOT NULL,
    email VARCHAR(254) NOT NULL,
    is_active TINYINT(1) NOT NULL,
    date_joined DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_cadastrarusuario_username (username),
    UNIQUE KEY uk_cadastrarusuario_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Cargos_Salarios.
CREATE TABLE Cargos_Salarios_cargo (
    nome VARCHAR(100) NOT NULL,
    descricao LONGTEXT NOT NULL,
    salario_base DECIMAL(10,2) NOT NULL,
    nivel VARCHAR(50) NOT NULL,
    salario_mercado DECIMAL(10,2) NULL,
    id BIGINT NOT NULL AUTO_INCREMENT,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Cargos_Salarios_salario (
    valor DECIMAL(10,2) NOT NULL,
    data_inicio DATE NOT NULL,
    data_fim DATE NULL,
    id BIGINT NOT NULL AUTO_INCREMENT,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Cargos_Salarios_departamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    nome VARCHAR(100) NOT NULL,
    descricao LONGTEXT NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Cargos_Salarios_cargo_departamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    cargo_id BIGINT NOT NULL,
    departamento_id BIGINT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_cargo_departamento_cargo
        FOREIGN KEY (cargo_id) REFERENCES Cargos_Salarios_cargo (id),
    CONSTRAINT fk_cargo_departamento_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Cargos_Salarios_salario_departamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    salario_base_id BIGINT NOT NULL,
    departamento_id BIGINT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_salario_departamento_salario
        FOREIGN KEY (salario_base_id) REFERENCES Cargos_Salarios_salario (id),
    CONSTRAINT fk_salario_departamento_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Colaboradores.
CREATE TABLE Colaboradores_colaborador (
    id BIGINT NOT NULL AUTO_INCREMENT,
    nome VARCHAR(100) NOT NULL,
    cpf VARCHAR(11) NOT NULL,
    email VARCHAR(254) NOT NULL,
    data_admissao DATE NOT NULL,
    data_demissao DATE NULL,
    data_nascimento DATE NOT NULL,
    telefone VARCHAR(15) NOT NULL,
    status TINYINT(1) NOT NULL,
    foto VARCHAR(100) NULL,
    cargo_id BIGINT NOT NULL,
    salario_id BIGINT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_colaborador_cpf (cpf),
    UNIQUE KEY uk_colaborador_email (email),
    CONSTRAINT fk_colaborador_cargo
        FOREIGN KEY (cargo_id) REFERENCES Cargos_Salarios_cargo (id),
    CONSTRAINT fk_colaborador_salario
        FOREIGN KEY (salario_id) REFERENCES Cargos_Salarios_salario (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Colaboradores_bonificacao (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    valor DECIMAL(10,2) NOT NULL,
    data DATE NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_bonificacao_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Colaboradores_curriculo (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    arquivo VARCHAR(100) NOT NULL,
    data_upload DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_curriculo_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Configuracoes.
CREATE TABLE Configuracoes_configuracao (
    id BIGINT NOT NULL AUTO_INCREMENT,
    chave VARCHAR(100) NOT NULL,
    valor VARCHAR(255) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_configuracao_chave (chave)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Configuracoes_configuracaousuario (
    id BIGINT NOT NULL AUTO_INCREMENT,
    usuario_id INT NOT NULL,
    modo_escuro TINYINT(1) NOT NULL,
    modo_contraste TINYINT(1) NOT NULL,
    tamanho_fonte VARCHAR(1) NOT NULL,
    receber_notificacoes TINYINT(1) NOT NULL,
    exibir_dados TINYINT(1) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_configuracao_usuario (usuario_id),
    CONSTRAINT fk_configuracao_usuario
        FOREIGN KEY (usuario_id) REFERENCES auth_user (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Dashboard.
CREATE TABLE Dashboard_dashboard (
    id BIGINT NOT NULL AUTO_INCREMENT,
    nome VARCHAR(100) NOT NULL,
    total DECIMAL(10,2) NOT NULL,
    criado_em DATETIME(6) NOT NULL,
    descricao LONGTEXT NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Dashboard_dashboard_colaboradores (
    id BIGINT NOT NULL AUTO_INCREMENT,
    dashboard_id BIGINT NOT NULL,
    colaborador_id BIGINT NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_dashboard_colaborador (dashboard_id, colaborador_id),
    CONSTRAINT fk_dashboard_colaboradores_dashboard
        FOREIGN KEY (dashboard_id) REFERENCES Dashboard_dashboard (id),
    CONSTRAINT fk_dashboard_colaboradores_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Dashboard_exportarrelatorio (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    data_exportacao DATETIME(6) NOT NULL,
    formato VARCHAR(10) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_exportarrelatorio_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Dashboard_taxasalarialpordepartamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    departamento_id BIGINT NOT NULL,
    taxa_salarial DECIMAL(5,2) NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_taxa_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Dashboard_atividade (
    id BIGINT NOT NULL AUTO_INCREMENT,
    mensagem VARCHAR(255) NOT NULL,
    categoria VARCHAR(60) NOT NULL,
    criado_em DATETIME(6) NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Dashboard_administradorpresenca (
    id BIGINT NOT NULL AUTO_INCREMENT,
    usuario_nome VARCHAR(150) NOT NULL,
    sessao_key VARCHAR(100) NOT NULL,
    ultimo_sinal DATETIME(6) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY unique_admin_presence_session (usuario_nome, sessao_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Desempenho.
CREATE TABLE Desempenho_desempenhogeral (
    id BIGINT NOT NULL AUTO_INCREMENT,
    data_avaliacao DATE NOT NULL,
    pontuacao_media DECIMAL(5,2) NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Desempenho_desempenhopordepartamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    departamento_id BIGINT NOT NULL,
    data_avaliacao DATE NOT NULL,
    pontuacao_media DECIMAL(5,2) NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_desempenho_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Desempenho_desempenhoporcolaborador (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    data_avaliacao DATE NOT NULL,
    pontuacao DECIMAL(5,2) NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_desempenho_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Perfil.
CREATE TABLE Perfil_perfil (
    id BIGINT NOT NULL AUTO_INCREMENT,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(254) NOT NULL,
    bio LONGTEXT NOT NULL,
    foto_url VARCHAR(200) NOT NULL,
    telefone VARCHAR(20) NOT NULL,
    endereco LONGTEXT NOT NULL,
    cargo_id BIGINT NULL,
    departamento_id BIGINT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_perfil_email (email),
    CONSTRAINT fk_perfil_cargo
        FOREIGN KEY (cargo_id) REFERENCES Cargos_Salarios_cargo (id)
        ON DELETE SET NULL,
    CONSTRAINT fk_perfil_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
        ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Perfil_fotoperfil (
    id BIGINT NOT NULL AUTO_INCREMENT,
    perfil_id BIGINT NOT NULL,
    imagem VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_foto_perfil_perfil (perfil_id),
    CONSTRAINT fk_foto_perfil
        FOREIGN KEY (perfil_id) REFERENCES Perfil_perfil (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Aplicativo Recrutamento, incluindo curriculo e analise com IA.
CREATE TABLE Recrutamento_recrutamentogeral (
    id BIGINT NOT NULL AUTO_INCREMENT,
    titulo VARCHAR(150) NOT NULL,
    cargo_id BIGINT NULL,
    departamento VARCHAR(40) NOT NULL,
    status VARCHAR(20) NOT NULL,
    data_recrutamento DATE NOT NULL,
    salario DECIMAL(10,2) NOT NULL,
    numero_candidatos INT NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_vaga_cargo
        FOREIGN KEY (cargo_id) REFERENCES Cargos_Salarios_cargo (id)
        ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Recrutamento_candidato (
    id BIGINT NOT NULL AUTO_INCREMENT,
    vaga_id BIGINT NULL,
    nome VARCHAR(150) NOT NULL,
    email VARCHAR(254) NOT NULL,
    telefone VARCHAR(30) NOT NULL,
    cargo_id BIGINT NOT NULL,
    pretensao_salarial DECIMAL(10,2) NOT NULL,
    match_ai DECIMAL(5,2) NULL,
    resumo LONGTEXT NOT NULL,
    curriculo VARCHAR(100) NULL,
    analise_ia JSON NOT NULL,
    status_analise VARCHAR(30) NOT NULL,
    data_analise DATETIME(6) NULL,
    data_cadastro DATE NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_candidato_vaga
        FOREIGN KEY (vaga_id) REFERENCES Recrutamento_recrutamentogeral (id),
    CONSTRAINT fk_candidato_cargo
        FOREIGN KEY (cargo_id) REFERENCES Cargos_Salarios_cargo (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Recrutamento_recrutamentopordepartamento (
    id BIGINT NOT NULL AUTO_INCREMENT,
    departamento_id BIGINT NOT NULL,
    data_recrutamento DATE NOT NULL,
    numero_candidatos INT NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_recrutamento_departamento
        FOREIGN KEY (departamento_id) REFERENCES Cargos_Salarios_departamento (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Recrutamento_recrutamentoporcolaborador (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    data_recrutamento DATE NOT NULL,
    numero_candidatos INT NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_recrutamento_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE TABLE Recrutamento_relatoriodocurriculo (
    id BIGINT NOT NULL AUTO_INCREMENT,
    colaborador_id BIGINT NOT NULL,
    data_analise DATE NOT NULL,
    resultado VARCHAR(100) NOT NULL,
    comentarios LONGTEXT NOT NULL,
    PRIMARY KEY (id),
    CONSTRAINT fk_relatorio_curriculo_colaborador
        FOREIGN KEY (colaborador_id) REFERENCES Colaboradores_colaborador (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Dados iniciais para os formularios e relatorios.
INSERT INTO Cargos_Salarios_cargo (nome, descricao, salario_base, nivel) VALUES
    ('Analista de RH', 'Responsável por recrutamento e gestão de pessoas', 4500.00, 'Técnico (Y2)'),
    ('Desenvolvedor', 'Responsável por desenvolvimento de sistemas', 6500.00, 'Técnico (Y2)'),
    ('Gerente', 'Responsável pela coordenação do setor', 9000.00, 'Técnico (Y2)');

INSERT INTO Cargos_Salarios_salario (valor, data_inicio, data_fim) VALUES
    (4500.00, '2024-01-01', NULL),
    (6500.00, '2024-01-01', NULL),
    (9000.00, '2024-01-01', NULL);

INSERT INTO Cargos_Salarios_departamento (nome, descricao) VALUES
    ('Recursos Humanos', 'Departamento responsável por pessoas e processos internos'),
    ('Tecnologia', 'Departamento responsável por sistemas e infraestrutura'),
    ('Operações', 'Departamento responsável pela execução das atividades da empresa');

INSERT INTO Configuracoes_configuracao (chave, valor) VALUES
    ('empresa_nome', 'Talentify'),
    ('versao_sistema', '1.0.0');
