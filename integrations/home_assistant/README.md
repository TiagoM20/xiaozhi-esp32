# LUMI HUB + Home Assistant + XiaoZhi MCP

**Preparação de integração (10-12-2026). Não está ligada a uma instância real.**

## Arquitetura acordada

```text
LUMI DESK (ESP32-S3, firmware V8.5 estável)
       |
       | MQTT/UDP ou WebSocket XiaoZhi (voz Raquel)
       v
XiaoZhi Cloud / agente LUMI
       |
       | MCP WSS autorizado pelo utilizador
       v
Home Assistant sempre ligado (Green / Raspberry Pi / mini-PC)
       |
       | Integrações HA e entidades explicitamente expostas
       v
TV LG / outros dispositivos autorizados

LUMI HUB no Blackview TAB15 = painel/cliente; NÃO hospeda HA nem fica no
caminho entre a voz da DESK e XiaoZhi.
```

Não alterar a firmware estável da DESK para ligar o Home Assistant. A ligação
MCP deve ser efetuada no Home Assistant através da integração HACS.

## Dependências reais

- Instância Home Assistant operacional e acessível. **Ainda não foi identificado
  um URL/host autorizado para este projeto.**
- Conta XiaoZhi com o agente LUMI e o respetivo endpoint *MCP Access Point*.
  Não incluir o URL com token em ficheiros, imagens, logs ou commits Git.
- Home Assistant Community Store (HACS) e acesso de administrador local.
- Integração comunitária: https://github.com/c1pher-cn/ha-mcp-for-xiaozhi
  (versão estável verificada em 10-12-2026: v0.2.4).
- Confirmar compatibilidade do pacote Python `mcp` da integração com o HA
  instalado; não forçar downgrade de dependências comuns.

## Instalação e autorização, quando existir instância HA

1. Abrir **HACS** na instância HA. Procurar **MCP Server for XiaoZhi** / 
   **ha-mcp-for-xiaozhi**. Instalar a versão estável compatível.
2. Reiniciar o Home Assistant, sem reiniciar a LUMI DESK.
3. Em **Definições > Dispositivos e Serviços > Adicionar integração**,
   procurar **MCP Server for XiaoZhi**.
4. Introduzir o URL MCP completo do **agente LUMI**, copiado diretamente da
   consola XiaoZhi. É um segredo: o token fica apenas na configuração HA.
5. Na seleção de APIs, iniciar somente com as entidades/ações de consulta
   expostas ao **Assist**. Não expor administração, fechaduras, alarmes,
   câmaras sensíveis, apagar dados ou comandos de alto risco.
6. Confirmar na consola XiaoZhi que as ferramentas MCP autorizadas surgem
   no agente. Testar **uma consulta de estado**, primeiro.
7. Testar uma única ação de baixo risco (por exemplo desligar/ligar uma luz
   de teste), depois de verificar que o dispositivo certo está selecionado.
8. Só depois acrescentar a TV LG e outros dispositivos. O aspirador exige
   confirmação de suporte pela integração específica do fabricante.

## Preflight somente leitura (Windows/Linux/Mac)

Usar `ha_preflight.py` para confirmar rede e autorização **sem alterar
qualquer entidade**. Requer Python 3 e o endereço real da tua instância HA.

PowerShell:

```powershell
$env:HA_URL = "http://homeassistant.local:8123"
$secure = Read-Host "Token Home Assistant" -AsSecureString
$ptr = [Runtime.InteropServices.Marshal]::SecureStringToBSTR($secure)
try {
    $env:HA_TOKEN = [Runtime.InteropServices.Marshal]::PtrToStringBSTR($ptr)
} finally {
    [Runtime.InteropServices.Marshal]::ZeroFreeBSTR($ptr)
}
python .\integrations\home_assistant\ha_preflight.py
Remove-Item Env:\HA_TOKEN
```

O exemplo de hostname é ilustrativo; o script não presume que exista.
O token HA é necessário para **este teste HTTP** e é distinto do token MCP
XiaoZhi. Não o gravar em ficheiros, páginas do HUB ou no GitHub.

O script usa exclusivamente GET /api/ e GET /api/states. Não imprime
estados dos equipamentos, credenciais, tokens ou URLs completos.

## Âmbito por componentes

| Componente | Alteração |
| --- | --- |
| LUMI DESK V8.5 | Nenhuma |
| Firmware V9 | Experimento independente, nunca requisito do HA |
| Agente XiaoZhi | Ativar MCP no agente depois de autorizar |
| Home Assistant | Instalar/autorizar integração, expor entidades escolhidas |
| LUMI HUB (site privado) | Não alterar nem publicar até aprovar implementação |
| Tablet Blackview TAB15 | Interface, não servidor Home Assistant |

## Testes de aceitação

- [ ] HA responde à API local com autenticação correta e sem erro.
- [ ] Endpoint MCP liga à consola XiaoZhi usando apenas segredo HA local.
- [ ] O agente lista *apenas* ferramentas/entidades permitidas.
- [ ] «Qual é o estado da televisão?» lê um estado real do HA.
- [ ] Uma ordem explícita sobre uma entidade autorizada atua no equipamento certo.
- [ ] DESK continua com áudio Raquel e funções V8.5, sem modificação OTA.
- [ ] Desligar a integração HA remove as ferramentas do XiaoZhi (reversível).

## Segurança e limitações

A ligação **não está ativa** enquanto faltarem a instância HA, a instalação
HACS e as autorizações de utilizador. Não guardar nenhum token MCP nos
ficheiros do repositório, e não reutilizar tokens que tenham sido expostos em
público. Restringir o que o Assist expõe e testar consultas primeiro.

O painel privado **LUMI DESK CORE / LUMI HUB** existente não deve ser
substituído, republicado nem migrado por esta preparação. A integração
direta XiaoZhi–HA elimina a obrigação de manter um PC Windows ligado
para servir a voz, mas **Home Assistant precisa de um anfitrião permanente**.
