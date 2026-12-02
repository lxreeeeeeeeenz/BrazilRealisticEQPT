![BrazilRealisticEQPT](imagens/lancamento.png)

# BrazilRealisticEQPT

Deixa as pinturas brasileiras do ToLiss A320 (X-Plane 12) com os equipamentos do avião real. O programa lê a matrícula de cada pintura e consulta uma lista de 164 aviões da LATAM Brasil.

## Como usar

Você precisa do Windows e do Python 3.

1. Clique no botão verde **Code** e depois em **Download ZIP**.
2. Extraia o ZIP.
3. Abra o `INICIAR.bat`.
4. Clique em **Aplicar alterações**.

Se a sua aeronave não aparecer, clique em **Procurar...** e escolha a pasta dela.

## O que muda

- DCDU: as telas do CPDLC.
- ROW/ROPS: só funciona com o [mod ROWROPS](https://github.com/lxreeeeeeeeenz/ToLiss-A320-ROWROPS), que exige o ToLiss A320 v1.2.1 build 1659 original. Este programa não verifica se a sua cópia é original.

O tipo de instrumento standby aparece no relatório, mas não é alterado.

## Como desfazer

Antes de alterar, o programa copia o arquivo original para a pasta `_BrazilRealisticEQPT_backups`, dentro da pasta da aeronave. Para desfazer, copie o `livery.tlscfg` de volta para a pintura.

## Corrigir a lista

A lista fica em `programa/EQUIPAMENTOS_REAIS_BRASIL.txt`, com um avião por linha. Se achar um erro, abra uma issue.

---

Projeto sem vínculo com LATAM, ToLiss, Airbus ou Laminar Research.
