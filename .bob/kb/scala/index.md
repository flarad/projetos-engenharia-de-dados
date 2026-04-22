# Scala Knowledge Base

> **Purpose**: Base de conhecimento para desenvolvimento com Scala, cobrindo fundamentos da linguagem, programação funcional, ecossistema e padrões de projeto.
> **Status**: Draft inicial

## Quick Navigation

### Concepts

| File | Purpose |
|------|---------|
| [concepts/basics.md](concepts/basics.md) | Sintaxe básica, tipos, variáveis, funções e controle de fluxo |
| [concepts/oop-fp.md](concepts/oop-fp.md) | Integração entre orientação a objetos e programação funcional |
| [concepts/collections.md](concepts/collections.md) | List, Seq, Vector, Map, Set e transformações funcionais |
| [concepts/type-system.md](concepts/type-system.md) | Traits, case classes, generics, implicits/givens e type classes |
| [concepts/error-handling.md](concepts/error-handling.md) | Option, Try, Either e estratégias para tratamento de erros |

### Patterns

| File | Purpose |
|------|---------|
| [patterns/fp-service-design.md](patterns/fp-service-design.md) | Estruturação de serviços com composição funcional |
| [patterns/http-api.md](patterns/http-api.md) | Padrões para APIs HTTP com frameworks Scala |
| [patterns/data-pipeline.md](patterns/data-pipeline.md) | Processamento de dados com Spark/Scala e pipelines |
| [patterns/testing.md](patterns/testing.md) | Estratégias de testes unitários e de integração |
| [patterns/concurrency.md](patterns/concurrency.md) | Futures, effects e concorrência segura |

---

## Quick Reference

- [quick-reference.md](quick-reference.md) - Tabelas rápidas de sintaxe, coleções e padrões comuns

---

## Key Concepts

| Concept | Description |
|---------|-------------|
| **Case Classes** | Estruturas imutáveis com suporte automático a comparação e pattern matching |
| **Traits** | Reuso de comportamento e abstração de contratos |
| **Pattern Matching** | Seleção declarativa de fluxos baseada em tipos e estruturas |
| **Collections API** | Transformações imutáveis com `map`, `flatMap`, `filter`, `fold` |
| **Option/Try/Either** | Modelagem explícita de ausência, falha e erro |
| **Futures / Effects** | Execução assíncrona e controle de efeitos |
| **Type Classes** | Extensão de comportamento sem herança direta |
| **Build Tooling** | Gerenciamento de projeto com sbt ou Mill |

---

## Learning Path

| Level | Files |
|-------|-------|
| **Beginner** | concepts/basics.md, concepts/collections.md |
| **Intermediate** | concepts/oop-fp.md, concepts/error-handling.md, patterns/testing.md |
| **Advanced** | concepts/type-system.md, patterns/fp-service-design.md, patterns/concurrency.md, patterns/data-pipeline.md |

---

## Agent Usage

| Agent | Primary Files | Use Case |
|-------|---------------|----------|
| scala-specialist | All files in this KB | Suporte para modelagem, programação funcional, APIs, pipelines de dados, testes e boas práticas com Scala |

---

## Suggested Directory Structure

```text
.claude/kb/scala/
├── index.md
├── quick-reference.md
├── concepts/
│   ├── basics.md
│   ├── oop-fp.md
│   ├── collections.md
│   ├── type-system.md
│   └── error-handling.md
└── patterns/
    ├── fp-service-design.md
    ├── http-api.md
    ├── data-pipeline.md
    ├── testing.md
    └── concurrency.md
```

## Writing Guidelines

- Manter arquivos curtos e objetivos
- Priorizar exemplos práticos e idiomáticos
- Registrar como o projeto usa Scala, não apenas teoria genérica
- Separar conceitos de padrões de implementação
- Atualizar a KB conforme decisões arquiteturais forem surgindo