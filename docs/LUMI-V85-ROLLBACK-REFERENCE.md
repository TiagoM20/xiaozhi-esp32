# LUMI DESK — Referência estável V8.5 (10-12-2026)

O utilizador confirmou funcionamento da V8.5 em 20-11-2026. Não substituir
esta referência por experiências WakeNet, áudio AFE ou movimento.

## Identificadores imutáveis

- **Código exato**: commit `03c8428c00a5785a119aff9906343555b13698e1`.
- **Branch de referência**:
  `stable/lumi-v8.5-working-20261210` (não adicionar commits a este ramo).
- **Release de aplicação original**:
  https://github.com/TiagoM20/xiaozhi-esp32/releases/tag/lumi-2.6.0-v85-immersive-44782384846
- **Pacote ZIP da release**:
  `LUMI-260-OURO-CANDIDATA-NAO-INSTALAR.zip`
  SHA-256 `75bfc25919f17142213f94c0368445ec8482a7f63e1958e5bde743c43389abb7`
  tamanho `2276270` bytes.
- **Manifesto**:
  SHA-256 `f0b800bda181b95c0a14dc82b98acc2c11d6ec8e9b9ec9c90bc6e928319c8bfe`.
- **SHA-256 da app compilada**:
  `29df89c964a1a4ec3fa85d51a0208cbbab44a6dd0517307b3489910815b1d69a`.
- **Waveshare**: ESP32-S3-Touch-LCD-1.54, flash 16 MB, PSRAM 8 MB.
- **MAC comunicado nos testes anteriores**: `28:84:85:56:eb:58`.

## Funcionalidade da V8.5

- Caras douradas e olhos grandes, modo imersivo.
- Indicadores Wi-Fi/rede/bateria ocultos; toque no topo revela por 6 segundos.
- 3 efeitos sonoros ao toque e 2 ao abanão, sem voz extra.
- Botão PWR e toque longo iniciam comunicação manual.
- Áudio RAW com codec XiaoZhi, **AFE/WakeNet desativado** por precaução.
- Sem alterações a NVS, assets, tabela de partições, nem bootloader durante
  o build da app.

## O que isto NÃO é

O ZIP publicado contém aplicação e manifesto, **não é um dump integral dos
16 MB da tua flash**. O backup completo, a tabela de partições e a informação
de rollback são locais no computador Windows, na pasta do CORE. Não foram
incluídos no GitHub por poderem conter Wi-Fi, tokens e outras configurações.

A versão estável deve continuar operacional na DESK. Para testar futuras
firmwares, exigir:
1. Backup completo de 16 MB validado para o MAC correto;
2. Confirmação da tabela de partições ativa e OTA anterior;
3. Reposição testada antes de tocar nos recursos da flash;
4. Firmware+assets compatíveis e manifestos verificados;
5. Nenhum `erase-flash` automático.

## Experiências separadas

- V9 WakeNet10 PT: `experiment/lumi-v9-wakenet10-diagnostics-20261210`.
- V8.6 expressões e movimento: `experiment/lumi-v86-expressions-motion-only-20261210`.
- Home Assistant MCP: `feature/lumi-hub-home-assistant-mcp-20261210`.

Não usar ramos experimentais como fonte de recuperação da V8.5.
