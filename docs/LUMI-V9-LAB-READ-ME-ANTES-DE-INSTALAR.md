# LUMI DESK V9 LAB — WakeNet10 português (NÃO INSTALAR)

**Data:** 10-12-2026  
**Estado:** experimental, só compilação/diagnóstico, sem instalar.

## Objetivo

Verificar se o WakeNet10 português `wn10_pt_olaesp` e o ESP-SR 2.6.2
podem coexistir com a Waveshare ESP32-S3-Touch-LCD-1.54 (16 MB flash, 8 MB PSRAM)
sem reproduzir os bloqueios AFE da antiga V5–V8.

- O modelo deteta **«Olá ESP»**, não **«Olá LUMI»**.
- A voz Raquel, os comandos por botão, o ecrã e os sons atuais não devem ser
  alterados no firmware V8.5 que já funciona.
- Base da interface: ramificação congelada da V8.5.
- Base do código XiaoZhi: commit exato
  `67ca62d4bb7d91e514d7ccd5e6977745002f41f4`.
- ESP-SR é uma dependência **separada** e é atualizado para 2.6.2
  **apenas nesta compilação**.
- As verificações AFE geram logs `LUMI_V9_DIAG` com as fases de
  inicialização, heap livre, modelo detetado e pontos antes/depois de criar o AFE.
- Esta revisão não inclui nenhuma escrita ou instalação no hardware.

## O que já pode ser verificado

O workflow `.github/workflows/lumi-v9-lab-wakenet10.yml`
compila num runner independente (na branch principal) e deve validar:
`CONFIG_SR_WN_WN10_PT_OLAESP=y`, `CONFIG_USE_AFE_WAKE_WORD=y`,
`CONFIG_USE_DEVICE_AEC=y` desativado e ESP-SR fixo em 2.6.2.

Se a compilação não passar, a experiência fica bloqueada.

## Requisitos para uma fase futura de testes físicos

1. Confirmar o SHA-256 e o tamanho de um **backup real completo de 16 MB**
   da mesma placa MAC `28:84:85:56:eb:58` (guardado no Windows).
2. Ler e comparar a tabela de partições; não presumir endereços OTA/assets.
3. Construir um pacote consistente: app + partição assets da MESMA versão
   ESP-SR e do MESMO modelo, sem confundir modelos de outros builds.
4. Validar um mecanismo de reposição do boot/OTA anterior antes de flashear.
5. Arranque em série a baixa velocidade e recolha completa de
   `LUMI_V9_DIAG`; confirmar ausência de erros TLSF e AFE.
6. Só depois testar a frase «Olá ESP» a diferentes distâncias e ruído, sem
   iniciar conversa automaticamente enquanto se verifica o codec.
7. Se houver erro, restaurar a V8.5 original; não apagar NVS ou assets sem
   um backup específico dessas partições.

**Não instalar a app V9 isoladamente**: os assets WakeNet antigos da DESK
foram previamente associados ao bloqueio de áudio.
Um hash coincidente do nome do modelo não prova compatibilidade de bytes
entre versões de ESP-SR.

## Separação da experiência visual

Reações faciais/movimento: `experiment/lumi-v86-expressions-motion-only-20261210`.
Isto continua com o áudio RAW da V8.5 e não ativa WakeNet.
Home Assistant MCP também é independente da firmware V9.
