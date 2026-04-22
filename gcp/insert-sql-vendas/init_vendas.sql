-- Script de inicialização do banco de dados de Vendas
-- Database: vendas_db

-- Tabela de Produtos
CREATE TABLE IF NOT EXISTS produtos (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    categoria VARCHAR(100),
    preco DECIMAL(10, 2) NOT NULL,
    estoque INTEGER DEFAULT 0,
    ativo BOOLEAN DEFAULT true,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    atualizado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Vendedores
CREATE TABLE IF NOT EXISTS vendedores (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(200) NOT NULL,
    email VARCHAR(200) UNIQUE NOT NULL,
    telefone VARCHAR(20),
    comissao_percentual DECIMAL(5, 2) DEFAULT 5.00,
    ativo BOOLEAN DEFAULT true,
    data_contratacao DATE NOT NULL,
    criado_em TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de Pedidos
CREATE TABLE IF NOT EXISTS pedidos (
    id SERIAL PRIMARY KEY,
    vendedor_id INTEGER REFERENCES vendedores(id),
    cliente_nome VARCHAR(200) NOT NULL,
    cliente_email VARCHAR(200),
    data_pedido TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    valor_total DECIMAL(12, 2) NOT NULL,
    status VARCHAR(50) DEFAULT 'pendente',
    observacoes TEXT
);

-- Tabela de Itens do Pedido
CREATE TABLE IF NOT EXISTS itens_pedido (
    id SERIAL PRIMARY KEY,
    pedido_id INTEGER REFERENCES pedidos(id) ON DELETE CASCADE,
    produto_id INTEGER REFERENCES produtos(id),
    quantidade INTEGER NOT NULL,
    preco_unitario DECIMAL(10, 2) NOT NULL,
    subtotal DECIMAL(12, 2) NOT NULL
);

-- Inserir dados de exemplo
INSERT INTO produtos (nome, categoria, preco, estoque) VALUES
    ('Notebook Dell', 'Informática', 3500.00, 15),
    ('Mouse Logitech', 'Periféricos', 89.90, 50),
    ('Teclado Mecânico', 'Periféricos', 450.00, 30),
    ('Monitor LG 24"', 'Monitores', 899.00, 20),
    ('Webcam HD', 'Periféricos', 250.00, 25);

INSERT INTO vendedores (nome, email, telefone, comissao_percentual, data_contratacao) VALUES
    ('João Silva', 'joao.silva@vendas.com', '11-98765-4321', 5.00, '2023-01-15'),
    ('Maria Santos', 'maria.santos@vendas.com', '11-98765-4322', 6.00, '2023-03-20'),
    ('Pedro Oliveira', 'pedro.oliveira@vendas.com', '11-98765-4323', 5.50, '2023-06-10');

INSERT INTO pedidos (vendedor_id, cliente_nome, cliente_email, valor_total, status) VALUES
    (1, 'Empresa ABC Ltda', 'contato@empresaabc.com', 4439.90, 'concluído'),
    (2, 'Tech Solutions', 'vendas@techsolutions.com', 1799.00, 'em_processamento'),
    (1, 'Startup XYZ', 'compras@startupxyz.com', 3500.00, 'concluído'),
    (3, 'Consultoria 123', 'admin@consultoria123.com', 539.90, 'pendente');

INSERT INTO itens_pedido (pedido_id, produto_id, quantidade, preco_unitario, subtotal) VALUES
    (1, 1, 1, 3500.00, 3500.00),
    (1, 2, 2, 89.90, 179.80),
    (1, 5, 3, 250.00, 750.00),
    (2, 4, 2, 899.00, 1798.00),
    (3, 1, 1, 3500.00, 3500.00),
    (4, 3, 1, 450.00, 450.00),
    (4, 2, 1, 89.90, 89.90);

-- Criar índices para melhor performance
CREATE INDEX idx_pedidos_vendedor ON pedidos(vendedor_id);
CREATE INDEX idx_pedidos_data ON pedidos(data_pedido);
CREATE INDEX idx_itens_pedido ON itens_pedido(pedido_id);
CREATE INDEX idx_itens_produto ON itens_pedido(produto_id);

-- Made with Bob