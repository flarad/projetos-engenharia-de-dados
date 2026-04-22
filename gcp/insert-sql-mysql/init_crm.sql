-- Script de inicialização do banco de dados CRM
-- Database: crm_db

-- Tabela de Leads
CREATE TABLE IF NOT EXISTS leads (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    empresa VARCHAR(200),
    cargo VARCHAR(100),
    origem VARCHAR(50),
    status VARCHAR(50) DEFAULT 'novo',
    pontuacao INT DEFAULT 0,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tabela de Campanhas
CREATE TABLE IF NOT EXISTS campanhas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    tipo VARCHAR(50),
    canal VARCHAR(50),
    data_inicio DATE NOT NULL,
    data_fim DATE,
    orcamento DECIMAL(12, 2),
    status VARCHAR(50) DEFAULT 'ativa',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tabela de Interações
CREATE TABLE IF NOT EXISTS interacoes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lead_id INT,
    tipo VARCHAR(50) NOT NULL,
    descricao TEXT,
    data_interacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    usuario_responsavel VARCHAR(100),
    resultado VARCHAR(100),
    FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Tabela de Oportunidades
CREATE TABLE IF NOT EXISTS oportunidades (
    id INT AUTO_INCREMENT PRIMARY KEY,
    lead_id INT,
    campanha_id INT,
    titulo VARCHAR(200) NOT NULL,
    valor_estimado DECIMAL(12, 2),
    probabilidade INT DEFAULT 50,
    estagio VARCHAR(50) DEFAULT 'qualificacao',
    data_fechamento_prevista DATE,
    status VARCHAR(50) DEFAULT 'aberta',
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (lead_id) REFERENCES leads(id),
    FOREIGN KEY (campanha_id) REFERENCES campanhas(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

-- Inserir dados de exemplo
INSERT INTO leads (nome, email, telefone, empresa, cargo, origem, status, pontuacao) VALUES
    ('Carlos Mendes', 'carlos.mendes@empresa1.com', '11-91234-5678', 'Empresa 1 Ltda', 'Gerente TI', 'website', 'qualificado', 85),
    ('Ana Paula', 'ana.paula@empresa2.com', '11-91234-5679', 'Empresa 2 SA', 'Diretora', 'indicacao', 'qualificado', 90),
    ('Roberto Lima', 'roberto.lima@empresa3.com', '11-91234-5680', 'Empresa 3 ME', 'Proprietário', 'evento', 'novo', 45),
    ('Juliana Costa', 'juliana.costa@empresa4.com', '11-91234-5681', 'Empresa 4 Corp', 'Analista', 'linkedin', 'contato', 60),
    ('Fernando Souza', 'fernando.souza@empresa5.com', '11-91234-5682', 'Empresa 5 Tech', 'CTO', 'website', 'qualificado', 95);

INSERT INTO campanhas (nome, tipo, canal, data_inicio, data_fim, orcamento, status) VALUES
    ('Campanha Verão 2024', 'promocional', 'email', '2024-01-01', '2024-03-31', 50000.00, 'concluida'),
    ('Webinar Tecnologia', 'educacional', 'online', '2024-04-01', '2024-04-30', 15000.00, 'ativa'),
    ('LinkedIn Ads Q2', 'aquisicao', 'social', '2024-04-01', '2024-06-30', 30000.00, 'ativa'),
    ('Evento Presencial', 'networking', 'presencial', '2024-05-15', '2024-05-15', 80000.00, 'planejamento');

INSERT INTO interacoes (lead_id, tipo, descricao, usuario_responsavel, resultado) VALUES
    (1, 'email', 'Enviado proposta comercial', 'vendedor1@empresa.com', 'positivo'),
    (1, 'ligacao', 'Follow-up da proposta', 'vendedor1@empresa.com', 'agendado_reuniao'),
    (2, 'reuniao', 'Apresentação do produto', 'vendedor2@empresa.com', 'interessado'),
    (3, 'email', 'Email de boas-vindas', 'marketing@empresa.com', 'aberto'),
    (4, 'ligacao', 'Qualificação inicial', 'vendedor1@empresa.com', 'qualificado'),
    (5, 'reuniao', 'Demo técnica', 'vendedor2@empresa.com', 'muito_interessado');

INSERT INTO oportunidades (lead_id, campanha_id, titulo, valor_estimado, probabilidade, estagio, data_fechamento_prevista, status) VALUES
    (1, 1, 'Implementação Sistema ERP', 150000.00, 75, 'negociacao', '2024-06-30', 'aberta'),
    (2, 2, 'Consultoria Estratégica', 80000.00, 85, 'proposta', '2024-05-31', 'aberta'),
    (5, 3, 'Licenças Software Enterprise', 200000.00, 90, 'negociacao', '2024-07-15', 'aberta'),
    (4, 2, 'Treinamento Equipe', 25000.00, 60, 'qualificacao', '2024-08-30', 'aberta');

-- Criar índices para melhor performance
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_leads_origem ON leads(origem);
CREATE INDEX idx_interacoes_lead ON interacoes(lead_id);
CREATE INDEX idx_interacoes_data ON interacoes(data_interacao);
CREATE INDEX idx_oportunidades_lead ON oportunidades(lead_id);
CREATE INDEX idx_oportunidades_campanha ON oportunidades(campanha_id);
CREATE INDEX idx_oportunidades_status ON oportunidades(status);

-- Made with Bob