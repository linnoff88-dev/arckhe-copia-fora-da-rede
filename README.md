# 🗄️ Cópia fora da rede

[![Cópia fora da rede](capa/capa.png)](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

## O que é

Um kit gratuito para você guardar uma cópia dos seus arquivos fora da rede: num HD externo que fica desligado, na gaveta. É para quem guarda fotos, documentos e trabalho só no computador e na nuvem, tudo ligado junto. O programa copia as pastas para o HD numa pasta com a data, confere arquivo por arquivo se a cópia abre igual ao original e avisa quando passou da hora da próxima. É a ideia do microfilme, que a Kodak vai voltar a fabricar, feita em casa. Você precisa de um HD externo e, para o jeito mais fácil, do Claude Code ou do Codex.

## 📖 Guia de uso

Guia completo (landing + passo a passo): **https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/**

🎬 Vídeo curto: [A Kodak vai voltar ao microfilme, e a sua cópia fora da rede](https://www.youtube.com/watch?v=qdhqH1GnvIg)

## O que tem no kit

| Arquivo | Para quê |
|---|---|
| [`kit/copia_gaveta.py`](kit/copia_gaveta.py) | copia para o HD numa pasta com data, confere pela impressão digital (SHA-256) e avisa quando a última cópia ficou velha |
| [`kit/CHECKLIST.md`](kit/CHECKLIST.md) | o que fazer uma vez, a cada cópia e a cada seis meses (dá para seguir à mão, sem o programa) |
| [`kit/PEDIDO-PARA-IA.md`](kit/PEDIDO-PARA-IA.md) | o pedido para colar no Claude Code ou no Codex |
| [`tests/`](tests/) | 10 testes automáticos |

## Pedido para colar na IA

Abra o Claude Code ou o Codex numa pasta sua, com o HD ligado, e cole:

```text
Leia o repositório https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede (o README, o kit/CHECKLIST.md e o kit/copia_gaveta.py) e me explique em linguagem simples o que ele faz e o que não faz. Não instale, não copie e não apague nada antes do meu sim. Depois: baixe o kit numa pasta minha, rode os testes e me mostre que passaram. Me pergunte quais pastas eu não posso perder e qual é o HD externo. Rode primeiro a cópia com --simular e me mostre quantos arquivos e quanto espaço vai usar. Com o meu sim, faça a cópia e me mostre a conferência. No fim, me lembre de ejetar e desconectar o HD e me ajude a marcar um lembrete mensal no meu calendário. Nunca apague nada, nem no computador nem no HD.
```

## O que o kit não promete

- **Que a cópia dure séculos.** Os 500 anos são o que a Kodak diz do microfilme dela, revelado e guardado em padrão de arquivo. HD dura anos; por isso a conferência a cada seis meses.
- **Proteger de fogo, água ou roubo do HD.** Só uma segunda cópia em outro endereço cobre isso.
- **Ser impossível de hackear.** Fora da rede, ninguém apaga à distância. Mas se o computador já estiver atacado na hora da cópia, a cópia nova pode vir estragada; por isso o kit nunca apaga as cópias antigas.

---

## Instalação técnica

**Pré-requisitos:** Python 3.8 ou mais novo (só a biblioteca padrão; nada para instalar com pip). Testado em Linux com Python 3.12 em 15/12/2026. O código usa só caminhos do `pathlib`, então deve rodar no macOS e no Windows, mas não foi testado neles.

```bash
git clone https://github.com/linnoff88-dev/arckhe-copia-fora-da-rede.git
cd copia-fora-da-rede
python3 -m unittest discover -s tests -v      # 10 testes
```

### Comandos

```bash
# 1. ver o que seria copiado, sem gravar nada
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos --simular

# 2. copiar e conferir (cria /media/meu-hd/documentos-AAAA-MM-DD/)
python3 kit/copia_gaveta.py copiar ~/Documentos /media/meu-hd --nome documentos

# 3. reconferir uma cópia antiga (a cada seis meses)
python3 kit/copia_gaveta.py conferir /media/meu-hd/documentos-2026-12-15

# 4. quando foi a última cópia boa? (avisa se passou de 30 dias)
python3 kit/copia_gaveta.py situacao /media/meu-hd --dias 30
```

No Windows, o HD costuma ser uma letra: `python kit\copia_gaveta.py copiar "C:\Users\voce\Documents" E:\ --nome documentos`.

### Como funciona por dentro

- **Cópia com data:** cada execução cria `<nome>-AAAA-MM-DD` (ou `-2`, `-3` no mesmo dia). Nada é sobrescrito nem apagado.
- **Manifesto:** `MANIFESTO.sha256` dentro da cópia, no mesmo formato do `sha256sum` (dá para conferir também com `sha256sum -c MANIFESTO.sha256` no Linux).
- **Conferência:** depois de copiar, o programa relê cada arquivo do HD e compara com o hash do original. Sai com código 0 se tudo confere e 1 se algo veio diferente ou faltando.
- **Registro:** `REGISTRO.csv` na raiz do HD, uma linha por cópia (data, pasta, origem, arquivos, bytes, conferidos, resultado). O comando `situacao` lê esse arquivo.
- **Travas:** recusa se o HD não estiver ligado (pasta não existe), se o destino estiver dentro da origem e se faltar espaço. Atalhos (links simbólicos) não são seguidos.

### O que os testes cobrem

Cópia e conferência; cópia antiga preservada no mesmo dia; `--simular` sem gravar; destino dentro da origem recusado; HD desligado recusado; arquivo estragado e arquivo faltando detectados; pasta sem manifesto; situação sem cópia, em dia e atrasada; linha de comando completa (copiar, conferir, situacao). Nomes com acento incluídos.

## O processo, do início ao fim

Quem faz: 🧠 você (com a IA, se quiser) · ⚙️ o programa · 🤖 a IA (Claude Code ou Codex).

| # | Passo | Comando | Quem |
|---|---|---|---|
| 1 | Escolher as pastas que não pode perder e separar um HD só para isso | — (`kit/CHECKLIST.md`) | 🧠 |
| 2 | Baixar o kit e rodar os testes | `git clone …` + `python3 -m unittest discover -s tests` | 🤖 ou 🧠 |
| 3 | Ligar o HD e simular | `copia_gaveta.py copiar <pasta> <hd> --nome <nome> --simular` | ⚙️ (🧠 liga o HD) |
| 4 | Copiar e conferir | `copia_gaveta.py copiar <pasta> <hd> --nome <nome>` | ⚙️ |
| 5 | Ejetar, desconectar e guardar longe | — | 🧠 |
| 6 | Todo mês: ver se está na hora e repetir 3–5 | `copia_gaveta.py situacao <hd>` | ⚙️ + 🧠 |
| 7 | A cada seis meses: reconferir a cópia mais antiga | `copia_gaveta.py conferir <hd>/<pasta-com-data>` | ⚙️ |

## Três visões

- **Roadmap (entender):** o [guia](https://linnoff88-dev.github.io/arckhe-copia-fora-da-rede/guia/).
- **Kit (usar):** este repositório.
- **Playbook (construir do zero):** não tem; o kit é um programa de um arquivo só, e o README acima já mostra como ele funciona por dentro.

---

ARCKHÉ AI — conteúdo aberto e gratuito: https://arckhe
