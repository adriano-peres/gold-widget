# Changelog — Ouro Widget

Histórico de versões extraído do docstring de `gold_widget.py` em 2026-12-08 (faxina). A partir daqui, releases novas entram neste arquivo.

Ouro Widget — preço do ouro (spot) no desktop.
v8.8 (dez/2026):
  * DEUS-Freeze RF v3.3 — causalidade: âncoras em step (fim da interpolação
    que vazava o futuro), SLOOS real FRED DRTSCILM (sloos.csv no snapshot +
    download semanal; âncoras 2026 chutadas arquivadas como fallback),
    lag de publicação NCO 4m/SLOOS 1m, warmup de 24 meses fora da série
    válida, mês parcial fora do mês oficial, freeze projetado com taper
    mensal e selo na UI (+ value_sem_freeze no fetch). Backtest causal
    7/7 e backlog 21/21 no standalone; placebo 2022 de 75% p/ 33%.
  * Integração: montagem única compute_from_dir (fim da duplicação
    main/widget), SystemExit do motor convertido p/ RuntimeError na borda
    (antes escapava do except Exception e matava a thread do poll em
    silêncio), CSV validado antes do replace, lock + .tmp único no
    download FRED, _hist_deus converte dias→meses (90D eram 90 meses),
    valor colorido por banda e decomposição em pontos na sublinha.
  * Testes: STATE_DIR via GOLDWIDGET_STATE_DIR (suítes não sujam mais o
    log/cache reais); nova test_deus_freeze_rf.py (12 testes do motor).
v5:
  * Tudo da v4 intacto (goldprice.dev como fonte principal do spot USD/BRL,
    baseline PAXG/awesomeapi, camada desktop, menu, arrastar, cache, 429...).
  * NOVO — cotações da CHINA (mapeadas em ~/gold-china-apis/RELATORIO.md),
    normalizadas pelas regras de exibição:
      - preço POR GRAMA     -> sempre BRL  (CNY/g x CNYBRL via awesomeapi)
      - preço por ONÇA TROY -> sempre USD  (mesmo vindo da China:
        CNY/oz ÷ USDCNY, com USDCNY = USDBRL ÷ CNYBRL)
    Fontes (grátis, sem chave):
      - Sina hq.sinajs.cn     : SGE Au99.99, Au(T+D) + hf_XAU (fallback USD)
      - Eastmoney push2delay  : futuro SHFE (113.aum); fallback SGE (118.*)
      - jijinhao/cngold       : base China Gold (JO_52683)
      - xxapi.cn              : barras de ouro de banco
v5.1:
  * Removidas, a pedido do usuário, as cotações:
      - CHINA · SPOT LONDRES (goldprice.org, CNY/oz)
      - CHINA · VAREJO / joalherias (jijinhao JO_42660, marcas xxapi)
      - CHINA · RECICLAGEM (xxapi 24K)
    Mantido o restante: spot principal USD/BRL, bolsas SGE/SHFE, referência
    base China Gold e barras de banco.
  * NOVO — fallback do spot principal: se goldprice.dev falhar, o spot USD
    vem da Sina (hf_XAU) e o BRL é derivado (USD x USDBRL awesomeapi).
  * NOVO — modo --dump: busca tudo sem abrir interface e imprime normalizado.
v5.2:
  * NOVO — cadeia de fallback em TODAS as fontes:
      - spot USD : goldprice.dev -> Sina hf_XAU -> goldprice.org
      - spot BRL : goldprice.dev -> derivado USD x USDBRL -> goldprice.org/BRL
      - FX       : awesomeapi -> currency-api (jsdelivr) -> open.er-api.com
      - baseline : Binance PAXG -> OKX PAXG-USDT (candles diários)
      - semana   : awesomeapi daily -> snapshot histórico jsdelivr (-7d)
      - SHFE     : Eastmoney 113.aum -> Sina nf_AU0
      - base CN  : jijinhao JO_52683 -> derivada do spot intl (hf_XAU x USDCNY)
      - barras   : xxapi -> cache por até 24h (depois sai da lista)
v5.3:
  * Fallbacks disparam também quando a fonte RESPONDE SEM DADO (antes só
    em exceção): Eastmoney SHFE f43="-" -> Sina nf_AU0; jijinhao sem
    JO_52683 -> base derivada.
  * Derivação (BRL e base CN) só com dado fresco: exige spot USD deste
    ciclo e câmbio com até FX_MAX_AGE (15 min); câmbio valida valores > 0.
  * Variação "no dia" pausa se o baseline (PAXG) for de outro dia UTC.
  * Indicador separado: "spot offline (cache)" no rodapé principal;
    China segue online com idade própria. Cache salvo em todo ciclo.
  * Lock entre poller e "Atualizar agora"; save_cache atômico
    (.tmp + os.replace); --dump tolera pct nulo.
v5.4 (ALTERAÇÃO LOCAL — não enviada ao repositório):
  * NOVO — seção "EUA · COMBUSTÍVEL": média semanal de VAREJO (bomba) da
    gasolina regular e do diesel on-highway nos EUA, em US$/gal com impostos.
   Fonte grátis sem chave: AmericasOilWatch /api/v1/us-prices, que replica
   as séries EIA EMM_EPMR / EMD_EPD2D (rota petroleum/pri/gnd).
v5.5 (ALTERAÇÃO LOCAL — não enviada ao repositório):
   * NOVO — fallback do combustível EUA (antes fonte única). Cadeia inteira
     de VAREJO de bomba com impostos (média nacional semanal; nada de
     atacado/platts/barril):
       - AmericasOilWatch                    [principal, como no v5.4]
       - EIA dnav oficial (HTML semanal)     [mesmas séries, fonte raiz]
       - FRED fredgraph.csv (GASREGW)        [cobre só a gasolina; o FRED
         não publica diesel de varejo]
       - EIA API v2 (petroleum/pri/gnd)      [se EIA_API_KEY no ambiente;
         chave grátis em eia.gov/opendata/register.php]
   * Cache de combustível vence após 14 dias (2 releases semanais
     perdidas), mesmo padrão das barras de banco (24 h).
v5.6 (fusão das forks local + instalada):
   * NOVO — seção "COMEX · FUTURO (GC=F)" (que só existia na cópia
     instalada): futuro ouro contínuo via chart do Yahoo Finance (grátis,
     sem chave), USD/oz, variação vs fechamento anterior e contango vs
     spot. O contínuo rola sozinho p/ o contrato mais líquido (dez/26;
     em nov/dez, fev/27). Falha isoladamente; marca "(cache)" após
     FUT_STALE (10 min).
    * O repo passa a ter TUDO: spot+China+COMEX+combustível EUA (v5.5).
v5.7:
   * NOVO — seção "BRASIL · RISCO SOBERANO": CDS soberano de 5 anos do
     Brasil em bps, com variação de 1 semana e probabilidade de default
     implícita (hipótese de 40% de recuperação). Fonte grátis sem chave:
     worldgovernmentbonds.com — POST JSON no REST interno deles
     (wp-json/country/v1/main), exigindo header Origin no host www (o
     apex está com o certificado SSL vencido desde out/2024; usar SEMPRE
     www). Cadeia: payload embutido no código -> se falhar, extrai o
     payload fresco da página do país e repete. Dado lento (e resposta
     de ~100 KB): refetch a cada 15 min; cache vence após 7 dias.
v5.8:
   * NOVO — fallback do CDS Brasil (antes WGB era fonte única). Cadeia:
     WGB (intraday) -> Investing.com SSR (EOD, delayed ~1 dia) -> cache 7d.
     O Investing expõe o BRGV5YUSAC=R como JSON embutido no __NEXT_DATA__
     da página do instrumento (urllib puro, sem chave). Check no
     lastUpdateTime (epoch ms): cotação mais velha que 4 dias = feed
     congelado -> é rejeitada e NÃO renova o cache (que vence em 7d).
     Pegadinha: o lastClose do SSR vem corrompido (190.23 com last
     121.08); fechamento anterior real = last - change. PD implícita
     calculada com a mesma fórmula do WGB (1 - exp(-s/(1-R)), rec. 40% —
      confere com o lastCdsDefaultProb deles, horizonte 1 ano).
 v5.9 (ALTERAÇÃO LOCAL — não enviada ao repositório):
    * TROCA da fonte do combustível EUA: sai a EIA SEMANAL com toda a
      cadeia (AmericasOilWatch -> dnav -> FRED -> API v2), entra a AAA
      Fuel Prices (gasprices.aaa.com) — média nacional DIÁRIA de varejo,
      gasolina regular e diesel, US$/gal. Motivo: a EIA só publica
      1x/semana (a API v2 não tem frequência diária de varejo —
      confirmado nos metadados) e o usuário quer o dado do dia. A AAA
      atualiza todo dia ("updated daily"; rede de postos OPIS/WEX).
      Sem chave: scrape da tabela nacional (table-mob) com urllib puro,
      mesmo padrão dos scrapes dnav/Investing já existentes. Variação
      exibida = vs ontem (linhas Current/Yesterday da tabela). Dado
      diário não muda no ciclo de 90 s: refetch no máx. 1/h
      (FUEL_REFETCH); cache vence após 14 dias (FUEL_MAX_AGE, inalterado).
 v4: BRL por grama; camada desktop; polling 90 s; backoff 429; baseline PAXG.
 v6.0:
    * NOVO — clique num valor abre um popup com o grafico do ativo no periodo
      escolhido (7D/1M/3M/6M/1A, conforme a fonte): spot USD/BRL (PAXG),
      COMEX GC=F (Yahoo), SGE/SHFE (SGE oficial/Eastmoney), base China Gold
      (derivada), barras (proxy SGE), combustiveis EUA (FRED), CDS 5 anos
      (Investing, 7D/1M). Clique simples abre; arrastar continua movendo;
      duplo-clique encosta no canto. Cursor de "mao" marca o que e clicavel.
      Menu botao-direito ganhou "Ver grafico". Sem dependencia nova: Canvas
      puro + urllib. Fallback: log local acumulado (~/.local/share/...).
 v6.1 (ESTA VERSAO):
    * NOVO — secao "NYMEX · DIESEL (HO=F)": futuro ULSD/heating oil (o
      benchmark do diesel da foto do TradingView HO1!), USD/gal, cotacao
      intraday do front-month com var. vs fechamento anterior. Alem do preco
      por galao, mostra o equivalente US$/barril (x42 — a escala em que o
      grafico da foto cotava: 210 = US$ 5.00/gal).
    * Cadeia de fallback:
        - Yahoo HO=F (chart API, como o GC=F)     [principal]
        - FXEmpire /commodities/ho (blob JSON do
          react-query no SSR; vendor Oanda; traz
          last/change/prevClose/lastUpdate/OI e
          futuresMonth p/ o rotulo do contrato)   [fallback 1]
        - Trading Economics (scrape market_last)  [fallback 2; referencia]
        - cache local, com etiqueta "(cache)" apos
          FUT_STALE (10 min) e expiracao em 4 dias
          (cobre o fim de semana sem pregao).
     * Refetch a cada HO_REFETCH (5 min; 2 futuros no mesmo IP do Yahoo nao
       pode virar martelada). Grafico historico: Yahoo HO=F (7D-1A) com
       fallback no log local. Falha isolada das demais secoes.
 v6.2 (ESTA VERSAO):
    * NOVO — secao "RUSSIA · CRUDE URALS": preco do Urals (blend de
      exportacao russo, FOB NW Europe/Primorsk), US$/barril com variacao
      do dia. Dado NAO existe em bolsa regular (Yahoo/FRED/Investing/TE
      nao tem serie de spot do Urals — verificado), e o spot vem de
      avaliacoes com 1-2 dias de atraso. Fontes gratis sem chave:
        - OilPrice.com oil-price-charts: tabela com a linha do Urals
          (data-name 'Urals-Brent'; GET puro, mesmo padrao dos scrapes
          AAA/dnav/Investing ja existentes)           [principal]
        - OilPrice.com /freewidgets/json_get_oilprices: POST JSON que o
          proprio grafico do blend usa (CSRF via /ajax/csrf; o POST
          exige header X-Requested-With, senao volta HTML) [fallback 1]
        - cache local, etiqueta "(cache)" e expiracao em 7 dias.
    * Refetch no max. 1/h (dado tem atraso de 1-2 dias; martelada nao
      adianta). Grafico historico (7D/1M/3M/6M/1A): series do mesmo
      endpoint freewidgets (periodos 4=1M, 6=3M, 5=1A), com fallback no
      log local. Falha isolada das demais secoes.
 v6.3 (ESTA VERSAO):
     * NOVO — secao "BRENT · CRUDE (BENCHMARK)": o benchmark global do
       petroleo (mar do Norte; precifica ~2/3 do crude mundial),
       US$/barril com variacao do dia. Cadeia:
         - Yahoo BZ=F (chart API, intraday do front-month; mesmo
           pipeline do GC=F/HO=F)                       [principal]
         - FXEmpire /commodities/brent-crude-oil (blob JSON do
           react-query no SSR; vendor Oanda — CFD BCO/USD realtime;
           last/change/percentChange/previousClose/high/low/
           lastUpdate; marker unico "vendorSymbol":"BCO/USD", blob
           DIFERENTE do do HO)                          [fallback 1]
         - OilPrice.com oil-price-charts, linha data-name
           'Brent-Crude' (data-id 46; avaliacao c/ ~11 min de atraso)
                                                        [fallback 2]
         - OilPrice.com /freewidgets/json_get_oilprices (blend_id=46;
           CSRF + X-Requested-With, como no Urals)       [fallback 3]
         - cache local, etiqueta "(cache)" apos FUT_STALE (10 min) e
           expiracao em 4 dias (cobre o fim de semana).
     * NOVO — backoff por SECAO (offline / 429): cadeia morta nao vira
       martelada. Cada secao com refetch proprio (GC=F, combustivel,
       CDS, HO=F, Urals, Brent) ganha um cooldown que dobra a cada
       falha consecutiva da cadeia (teto 30 min); "429" em qualquer
       degrau da cadeia conta como falha dupla. Sucesso zera o estado.
       A tabela do OilPrice.com (serve Urals E Brent) agora tem cache
       de 2 min p/ nao duplicar request entre as duas secoes.
     * GC=F (v5.6) ganha cadeia de fallback: Yahoo chart ->
       Trading Economics (scrape SSR, comma-tolerante) -> cache.
     * Grafico historico: Yahoo BZ=F (7D-1A), fallback no log local.
       Falha isolada das demais secoes.
 v6.4 PERFEITA (ESTA VERSAO — correcao dos 429 do GC=F):
     * GC=F vira cadeia de 6 fontes + cache: Yahoo-q1 -> Yahoo-q2 ->
       FXEmpire ouro (/commodities/gold, CFD Oanda) -> TradingEconomics ->
       goldprice.org (spot proxy) -> Sina hf_XAU (spot proxy) -> cache 4d.
       Qualquer degrau vivo salva o preco; UI mostra a fonte
       (Yahoo/FXE/TE/GPorg/Sina) e "(cache)" apos 10min.
     * Backoff POR FONTE: cada fonte tem cooldown proprio (429 = falha
       dupla + jitter). Fallback que salva NAO anistia a primaria morta —
       era esse o bug que martelava o Yahoo banido a cada 90s e eternizava
       o 429. Cadeia toda morta ainda ganha cooldown da secao (teto 30min).
     * GC_REFETCH 90s -> 5min (igual HO/Brent; 3x menos pressao no Yahoo),
       throttle 1,5s entre calls Yahoo, tentativa automatica query2 em 429,
       log com lock thread-safe, jitter no poller, GC expira em 4d como
       HO/Brent, HO/Brent ganham Yahoo-q2 + mesmo backoff por fonte.
 v6.5 (2026-09-17, a pedido do usuário):
     * REMOVIDO — seção "COMEX · FUTURO (GC=F)" e TODA a seção CHINA
       (BOLSAS SGE/SHFE, REFERÊNCIA Base China Gold, BARRAS DE BANCO).
       Buscas desativadas: Sina, Eastmoney, jijinhao, xxapi e cadeia Yahoo-GC.
       Mantidos: spot USD/BRL, combustível EUA, CDS, HO=F, Brent, Urals.
       Spot agora usa goldprice.dev -> goldprice.org (sem fallback Sina).
 v6.6 (ESTA VERSAO, a pedido do usuário):
     * NOVO — seção "FERTILIZANTE · UREIA", 2 linhas em US$/t:
         - "Uréia (spot intl.)"  : diário. O TE espelha o granular FOB
           GOLFO EUA (conferido: TE 460.00 == futuro CBOT UFV1! 460.0 no
           mesmo dia; por isso o rótulo não fala "Oriente Médio").
         - "Uréia CFR Brasil"    : futuro CBOT/CME "Urea (Granular) CFR
           Brazil" (UFB=F) — preço da ureia chegando no porto brasileiro.
     * Cadeias de fallback (cada fonte com cooldown próprio, igual v6.4):
         - spot : TradingEconomics (scrape market_last, mesmo scraper do
                  HO=F) -> TradingView scanner (POST JSON público, contínuo
                  CBOT:UFV1! — a MESMA base do TE) -> World Bank Pink Sheet
                  (xlsx mensal parseado com stdlib: zip + XML; série "Urea"
                  f.o.b. Oriente Médio, US$/mt — BASE DIFERENTE, por isso o
                  rodapé mostra "mensal") -> cache 14d.
         - CFR  : Yahoo UFB=F (chart API, q1 -> q2 em 429) -> TradingView
                  (CBOT:UFB1!) -> cache 14d.
         - Investigações que MORRERAM no teste (não viram degrau): CEPEA
           (sem indicador de ureia), FMI/PCPS (não tem ureia), FRED (só
           índice PPI), Investing/Barchart/CME (403/challenge), DBnomics
           (sem PCPS). Pink Sheet: a URL do xlsx muda de "safra" p/ safra
           -> descobre na página oficial (fallback: URL conhecida).
     * Refetch no máx. 1/h (dado diário; martelada não adianta); cooldown
       por fonte + por seção; cache vence em 14 dias.
      * Grafico no clique: ureia spot usa o Pink Sheet (mensal: 1M/3M/6M/1A;
        janela < ~2 meses cai no log local); CFR Brasil so tem o log local
        (1M). Menu "Ver grafico" ganhou as duas entradas. Falha isolada.
 v6.7 (ESTA VERSAO, a pedido do usuário):
      * NOVO — seção "ENXOFRE · SPOT CN": enxofre elemental (granular,
        spot da China — NÃO existe público em US$/t: Pink Sheet SEM série
        sulfur (conferido no xlsx), IMF/FRED/Yahoo/OilPrice/Investing
        sem, futuro não tem em bolsa nenhuma). As DUAS fontes vivas
        publicam CNY/t e espelham o MESMO mercado (conferido: SunSirs
        09-16 = 7704.00 == fech. anterior do TE):
          - TradingEconomics /commodity/sulfur (scrape market_last) [1º]
          - SunSirs EN prodetail-427 (tabela diária com 6 dias; o site
            tem anti-bot JS que seta o cookie HW_CHECK=<hash> e
            recarrega — replicado com urllib em 2 GETs)      [2º]
          - cache local, "(cache)" após 2h, expira em 14 dias.
      * Exibição em US$/t: price CNY ÷ USDCNY (USDCNY = USDBRL ÷ CNYBRL,
        3 fontes via fetch_fx). Câmbio velho (>FX_MAX_AGE) = mostra o
        CNY/t cru (rodapé avisa). Log do gráfico SÓ em US$/t (escala
        consistente; CNY cru não entra no histórico).
      * Gráfico no clique: 7D = tabela do SunSirs (6 pontos reais,
        convertidos com o USDCNY de agora, anotado no rodapé); 1M+
        = log local. Falha isolada das demais seções.
 v6.8 (ESTA VERSAO, a pedido do usuário):
      * NOVO — seção "CHINA · CRUDE SC (XANGAI)": futuro de crude da INE
        (Shanghai International Energy Exchange, o "Shanghai oil"), CNY/bbl
        exibido em US$/bbl. Investigação ao vivo (2026-09-17):
          - Yahoo NÃO tem SC=F (404 validado contra BZ=F 200 na mesma rota)
          - TradingView scanner não cobre futuros da INE (0 resultados)
          - SunSirs "Crude oil" (prodetail-1127) é o fechamento do BRENT em
            US$/bbl (105,83 == BZ=F), base errada p/ o SC -> fora
        Cadeia (cooldown por fonte, padrão v6.4):
          - Sina nf_SC0 [principal]: realtime-ish (sessão noturna 21:00-
            02:30 BJT); f[8] last, f[27] 昨结算 (settlement). PEGADINHA:
            f[10] (805,0) é o LIMITE-UP — nunca usar como fechamento
          - Eastmoney futsseapi /static/142_scm_qt (p vs j settlement)
          - Eastmoney push2delay 142.scm (f43/10, tick 0.1 CNY; o f170
            calcula vs limite-up -> NÃO serve como pct; degrau sem pct)
          - cache local, "(cache)" após FUT_STALE (10 min), expira 4 dias
        Variação do dia = convenção chinesa (vs settlement anterior, hoje
        -0,94%); Sina e futsseapi batem entre si. Conversão US$/bbl SÓ com
        USDCNY fresco (padrão do enxofre); sem câmbio: CNY/bbl cru.
        Gráfico no clique: kline diário 142.scm convertido ÷USDCNY de hoje,
        fallback no log local. Falha isolada das demais seções.
  v6.9 (ESTA VERSAO, a pedido do usuário):
      * NOVO — seção "EMIRADOS · CRUDE MURBAN": preço do Murban (blend de
        exportação de Abu Dhabi, precificado pela ADNOC; benchmark asiático
        oficial desde a ICE Futures Abu Dhabi). US$/bbl com variação do dia.
        Investigação ao vivo (2026-09-17): Yahoo NÃO tem MU=F/MOF=F/MURBAN
        (404/Not Found validado), TV scanner sem o ativo (0 resultados,
        testados ICEEUR:MURBAN/MOF1!/ADNOC:MURBAN1!), FXEmpire 404 e
        TradingEconomics /commodity/murban SEM cotação (página sem
        market_last). O Murban vive no OilPrice.com, mesma infra do Urals:
          - oil-price-charts: linha data-name 'Murban-Crude' (blend_id
            4464; GET puro; avaliação c/ delay de minutos — conferido:
            16-Minute Delay)                          [principal]
          - /freewidgets/json_get_oilprices (blend_id=4464; CSRF +
            X-Requested-With, como no Urals/Brent)    [fallback 1]
          - cache local, etiqueta "(cache)", expiração em 7 dias
            (padrão Urals: avaliação com atraso).
      * Refetch no máx. 1/h (dado de avaliação; martelada não adianta).
        Cooldown por fonte + por seção (padrão v6.4). A tabela do
        OilPrice.com agora serve Urals + Brent + Murban (cache 2 min já
        existente evita request duplicado entre as três seções).
      * Gráfico no clique (7D/1M/3M/6M/1A): séries do freewidgets (mesmos
        períodos do Urals: 4=1M, 6=3M, 5=1A), com fallback no log local.
        Falha isolada das demais seções.
  v7.0 (ESTA VERSAO, a pedido do usuário):
      * URALS com delay HALVO: investigação ao vivo (17/09/2026) achou a
        MESMA avaliação spot republicada em T+1 (o OilPrice.com repassa
        T+2 — conferido no mesmo instante: OilPrice 111.77/stamp 15-09
        vs TE e minfin 121.61/16-09). Cadeia nova, cada fonte com
        cooldown próprio (padrão v6.4):
          - TradingEconomics /commodity/urals-oil (scrape market_last,
            o MESMO scraper do HO=F/ureia/sulfur; data real do dado
            parseada do resumo '... USD/Bbl on September 16, 2026')
                                                        [1º, T+1]
          - minfin.com.ua /markets/oil/urals/ (tabela diária dd.mm.yyyy,
            GET puro sem chave, decimal com vírgula)    [2º, T+1]
          - OilPrice.com tabela (GET, como antes)        [3º, T+2]
          - OilPrice.com freewidgets (CSRF + XHR)        [4º, T+2]
        O delay do rodapé agora vem da DATA REAL do dado (diff em dias),
        não de texto fixo da fonte.
      * Investigação que MORREU (não viram degrau): Investing RU congelado
        desde 25/02/2026; CBR /hd_base/urals/ = 404 (série diária retirada
        do ar); SPIMEX (bolsa física/futuro FOB Primorsk, cotação de bolsa
        com 15 min de delay, em RUB) geo-bloqueia fora da Rússia (HTTP 000
        e transport error testados); ProFinance sem Urals; FRED/EIA/IMF/
        Pink Sheet mensais. Tempo real verdadeiro exige terminal pago
        (Bloomberg/Reuters/Argus/Platts).
  v7.1 (a pedido do usuário):
      * NOVO — janela REDIMENSIONÁVEL: arrastar a borda/canto invisível
        (6px nas bordas, 14px nos cantos; cursor muda por direção; nada
        aparece na UI). Resize DIRECIONAL: bordas oeste/norte movem a
        janela e ancoram o lado oposto (clamp reposiciona junto). Mínimo
        200x150 ("só o título visível"), máximo = tela. O TEXTO NÃO
        ESCALA: o conteúdo só reflowa.
      * NOVO — rolagem OCULTA: todo o conteúdo vive num frame interno
        dentro de um Canvas (body). SEM scrollbar na UI; quando o
        conteúdo não couber, a roda do mouse rola (wheel p/ vertical,
        Shift+wheel p/ horizontal; 1 passo = 1/10 da janela). Sem
        overflow: wheel ignorado e view presa no topo. Bind no toplevel
        cobre os labels criados dinamicamente; popups de gráfico (outro
        Toplevel) não são afetados.
      * NOVO — tamanho PERSISTENTE: last["win"] = {w,h} no cache normal
        (save_cache atômico já existente); restaurado no boot com clamp
        de tela. "Encostar no canto" (menu/duplo-clique) respeita o
        tamanho escolhido.
      * Nota de implementação: alças de resize são Frames translúcidos
        (bg igual ao fundo) filhos do frame da borda, com nome Tk
        explícito (edge_r/l/b/t, grip_se/sw/ne/nw) para debug/hit-test;
        guardas _resizing nos handlers de arraste (bindtags do toplevel
        disparavam o mover-janela junto com o resize).
 v7.2 (ESTA VERSAO, a pedido do usuário):
      * NOVO — seção "COBRE · COMEX (HG=F)": futuro contínuo do cobre
        (benchmark global do metal, US$/lb), cotação intraday com
        variação vs fechamento anterior. Posição: logo abaixo do
        OURO · SPOT (metal junto de metal).
      * Cadeia (cada fonte com cooldown próprio, padrão v6.4):
          - Yahoo HG=F (chart API, q1 -> q2 em 429)      [principal]
          - FXEmpire /commodities/copper (blob react-query do SSR;
            marker "vendorSymbol":"HG" único na página; quote direto no
            data, NÃO em prices[...] como o Brent). O top-level espelha
            o contrato MAIS LÍQUIDO (dez/26, OI 171.866 — conferido ao
            vivo; o front set/26 tem OI 1.363), por isso NÃO usamos o
            front-pick do HO=F: aqui o benchmark É o mais ativo.
            Mesma base do TE (conferido no mesmo instante: FXE 6.836
            vs TE 6.8306)                            [fallback 1]
          - TradingEconomics /commodity/copper (scrape market_last,
            mesmo scraper do HO=F/ureia/sulfur/urals) [fallback 2]
          - cache local, etiqueta "(cache)" após FUT_STALE (10 min) e
            expiração em 4 dias (cobre o fim de semana sem pregão).
      * Refetch no máx. 1/5min (intraday, igual HO/Brent; o throttle
        global de 1,5s do Yahoo e o 429 = falha dupla já protegem o
        HG=F, que disputa o mesmo IP do GC/HO/BZ). Gráfico no clique:
        série diária do Yahoo HG=F (7D-1A), fallback no log local.
        Falha isolada das demais seções.
  v7.3 (ESTA VERSAO, a pedido do usuário):
      * NOVO — linha "CU0 · SHFE" dentro da seção COBRE: o cobre da CHINA
        (contrato principal contínuo CU0 = 沪铜主连 da Shanghai Futures
        Exchange, CNY/t com tick 10; ~US$ 7.1/lb hoje vs US$ 6.8/lb do
        COMEX). MESMA UNIDADE da linha de cima (US$/lb) p/ comparar o
        prêmio SHFE de graça. Investigação ao vivo (2026-09-22): a Sina
        CU0 == CU2611 (contrato principal REAL, flag is-main=1; OI 23.3k)
        e o EM 113.cum é a série EMENDADA (nível ~0,4% diferente do
        contrato cru, pct próprio consistente). Cadeia (mesma infra
        validada do SC v6.8; cada fonte com cooldown próprio):
          - Sina nf_CU0 [principal]: realtime-ish (sessão noturna 21:00-
            01:00 BJT; a cotação "do dia" entra com a data do pregão
            seguinte); f[8]=último, f[27]=昨结算 (settlement — base da
            variação do dia, convenção chinesa)
          - Eastmoney futsseapi 113_cum_qt [2º]: p=último, j=昨结算
          - Eastmoney push2delay 113.cum [3º]: f43 na escala f152 (preço
            puro — o f170 calcula vs limite, não serve pct)
          - cache local, "(cache)" após FUT_STALE (10 min), expira 4 dias
        US$/lb = CNY/t ÷ USDCNY ÷ 2204.62262 (lb/t) — USDCNY FRESH do
        fetch_fx (3 fontes, ≤ 15 min); sem câmbio fresco: CNY/t cru
        (nunca com taxa velha). Var % calculada em CNY (idêntica em US$:
        a taxa é constante dentro do dia). Gráfico no clique: kline
        diário 113.cum (== Sina kline CU0, conferido: fech. 22/09
        111.320 nas duas) ÷ USDCNY ÷ lb, fallback no log local (US$/lb
        desde a v7.3). Falha isolada das demais seções.
  v8.0 (ESTA VERSAO, a pedido do usuário):
      * NOVO — seção "BRASIL · YIELD GOVERNO (NOMINAL)": curva nominal
        LTN/NTN em % a.a. (a do noticiário: 14,17% 10y). NÃO é a NTN-B
        real do WGB (7,38% 10y) — bases DIFERENTES, não misturam; o
        usuário escolheu SÓ a nominal. UMA linha exibida, com DROPDOWN
        ▾ para selecionar o vencimento (3m/6m/9m/1a/2a/3a/5a/8a/10a;
        seleção persiste no cache) + Δ do dia em PONTOS PERCENTUAIS
        (não % relativo — yield não se lê em % de %) + rodapé com a
        curva inteira. Posição: logo abaixo do CDS (Brasil c/ Brasil).
      * Cadeia (5 degraus, cooldown por fonte, padrão v6.4):
          - Investing tabela SSR /rates-bonds/brazil-government-bonds
            (GET puro; cada <tr id="pair_N"> tem pid-N-last, -last_close,
            -pc (Δ pp) e data epoch; vencimento do title 'Brazil
            10-Year' — o SLUG DISCORDA do título no 8y ('brazil-6-
            year-bond-yield' com title 'Brazil 8-Year'), por isso o
            título manda)                                [principal]
          - a mesma tabela no host m. (reserva de host)  [fallback 1]
          - TradingEconomics /brazil/government-bond-yield (SÓ 10y — os
            slugs 1y/2y/3y do TE são 404 genérico, validado; o Pchg do
            TE em títulos É Δ pp: -0.02 == '0.02 percentage points
            decrease' na própria descrição deles; data real do resumo
            '... eased to 14.17% on September 22, 2026')  [fallback 2;
            pulado quando o vencimento selecionado não é 10a]
          - Investing página do instrumento (SSR __NEXT_DATA__, mesmo
            padrão do CDS v5.8; bloco único com last/lastUpdateTime;
            EOD/delayed — last pode ser o fech. anterior) [fallback 3]
          - Investing API financialdata/historical (a MESMA do CDS
            v7.1; linha de HOJE da série diária — conferido vivo:
            1ª row do dia = 14.17)                        [fallback 4]
          - cache local 4d (cobre fds), "(cache)" após 2 refetches.
        pair IDs por vencimento fixados no código (capturados da
        tabela ao vivo 23/09/2026: 3M 1052514, 6M 1052515, 9M 24023,
        1Y 24024, 2Y 24025, 3Y 24026, 5Y 24027, 8Y 24028, 10Y 24029).
      * Gráfico no clique: série diária da API historical (7D/1M/3M/
        6M/1A), fallback no log local — que acumula TODOS os vencimentos
        do dropdown a cada ciclo. Δ em pp (não %). Falha isolada das
        demais seções.
  v8.1 (ESTA VERSAO, a pedido do usuário):
    * NOVO — seção "EUA · YIELD GOVERNO (TREASURY)": curva nominal UST
      em % a.a. (a do noticiário: 10y ~5,12%). Só a nominal — TIPS/real
      fica FORA (mesma regra da NTN-B no BR: bases não se misturam).
      Vencimentos padrão de mercado: 1m/3m/6m/1a/2a/3a/5a/7a/10a/20a/
      30a, MISTURANDO bills (≤1a, taxa de desconto), notes (2-10a) e
      bonds (20-30a) como o noticiário — com o tipo (bill/note/bond) no
      NOME do vencimento. UMA linha exibida, com DROPDOWN ▾ (seleção
      persiste no cache como 'us_yield_sel') + Δ do dia em PONTOS
      PERCENTUAIS + rodapé com a curva inteira. Posição: logo abaixo do
      yield BR (Brasil com EUA). Default: 10a.
    * Cadeia (6 degraus, cooldown por fonte, padrão v6.4; os nomes das
      fontes têm prefixo US p/ não colidir com o cooldown do BR):
          - Investing tabela SSR /rates-bonds/usa-government-bonds
            (o path dos EUA é 'usa-…', NÃO 'us-…'; cada <tr id="pair_N">
            tem pid-N-last, -pc (Δ pp) e -time; vencimento do title
            'United States 10-Year' no <a> — o 20y tem slug 'us-20-year-
            bond-yield' sem os pontos de 'u.s.-…' dos demais, por isso o
            título manda; 2m e 4m existem na tabela e ficam FORA da
            curva pedida)                                 [principal]
          - a mesma tabela no host m.                    [fallback 1]
          - TradingEconomics — SÓ os vencimentos com página própria
            validados 23/09/2026: 3m ('3-month-bill-yield'), 6m ('6-
            month-bill-yield'), 10a ('government-bond-yield' — o slug
            '10-year-bond-yield' do TE é 404), 20a ('20-year-bond-
            yield'), 30a ('30-year-bond-yield'); os demais são 404
            genérico                                        [fallback 2]
          - Investing página do instrumento (/rates-bonds/u.s.-10-year-
            bond-yield, SSR __NEXT_DATA__, padrão CDS)     [fallback 3]
          - Investing API financialdata/historical (linha de HOJE)  [4]
          - FRED DGS* (Treasury CMT oficial, EOD; curva inteira numa
            chamada fredgraph.csv: DGS1MO/DGS3MO/DGS6MO/DGS1/DGS2/
            DGS3/DGS5/DGS7/DGS10/DGS20/DGS30; completa o que os degraus
            de vencimento único não trouxeram, sem sobrescrever)  [5]
          - cache local 4d (cobre fds), "(cache)" após 2 refetches.
        pair IDs por vencimento fixados no código (capturados da tabela
        ao vivo 23/09/2026: 1M 23697, 3M 23698, 6M 23699, 1Y 23700,
        2Y 23701, 3Y 23702, 5Y 23703, 7Y 23704, 10Y 23705, 20Y 1161827,
        30Y 23706).
    * Gráfico no clique: série diária da API historical (7D/1M/3M/6M/1A)
      com fallback FRED e no log local (que acumula TODOS os vencimentos
      do dropdown a cada ciclo). Δ em pp. Falha isolada das demais seções.
  v8.2 (ESTA VERSAO, a pedido do usuário):
    * NOVO — seção "CÂMBIO · USD/BRL": linha visível com SÓ o valor do
      dólar em reais ("US$ 1 = R$ 5,1526", mid, 4 decimais pt-BR), estilo
      do spot do ouro. Posição: logo abaixo do OURO · SPOT. Não entra nas
      derivações (fetch_fx continua como estava, intacto).
    * fetch_usdbrl() SEPARADO com cadeia de 10 degraus — cada falha cai
      AUTOMATICAMENTE no próximo degrau, e se o próximo falhar cai em
      outro, até acabar; no fim cache 24h e senão "—". Mid = (compra+
      venda)/2 ou (bid+ask)/2; fonte de 1 número usa o número direto.
      Ordem validada ao vivo 24/09/2026 (intraday primeiro — o BCB/PTAX é
      fechamento DIÁRIO e fica ~0,5% atrás do intraday em horário de
      pregão; oficial entra como fallback):
          1. awesomeapi (bid/ask; /json/last/USD-BRL, reserva /json/all)
          2. Yahoo USDBRL=X (chart q2->q1; regularMarketPrice)
          3. TradingEconomics /brazil/currency (scrape market_last)
          4. floatrates (usd.json -> brl.rate)
          5. currency-api (pages.dev FRESCO -> jsDelivr, que fica preso
             na versão do pacote e serve cotação velha; reserva
             1/brl.usd)
          6. open.er-api.com (rates.BRL)
          7. frankfurter.dev (rates.BRL; .app redireciona p/ .dev)
          8. BCB SGS (10813 compra + 1 venda -> mid; api.bcb.gov.br)
          9. Olinda PTAX (CotacaoDolarDia -> CotacaoDolarPeriodo ->
             compra/venda -> mid)
         10. BCB SOAP www3 (getUltimoValorVO séries 1+10813 -> mid)
      Cooldown POR FONTE (padrão v6.4): fallback não anistia a fonte
      morta. Refetch 90s. Também sai no --dump. Falha isolada das demais
      seções.
  v8.3 (ESTA VERSAO, a pedido do usuário):
    * NOVO — BANDEJA DO SISTEMA (system tray): o widget agora SEMPRE inicia
      minimizado na bandeja (topo do GNOME, extensão AppIndicators ativa) e
      só aparece quando o usuário manda mostrar. Polling/cache/log seguem
      rodando em segundo plano mesmo com a janela oculta.
    * v8.3.1 — pump do loop GLib no _tick: o AppIndicator precisa do
      despacho GLib para manter o registro SNI vivo; sem bombear, o ícone
      sumia ~5s após o boot (set_status ACTIVE sozinho não segura). O pump
      é main_context_iteration(False) — só despacha o pendente, nunca
      bloqueia o Tk; falha aqui nunca quebra o widget.
    * Implementação: AyatanaAppIndicator3 via GI (pacote do sistema,
      gir1.2-ayatana-appindicator3 — zero dependência pip nova; stdlib do
      widget continua intacto). Ícone: círculo dourado gerado com Pillow
      (já instalado 10.2) em ~/.local/share/gold-widget/tray-gold.png,
      com fallback para ícone do tema se o Pillow/geração falhar.
    * Limitação REAL do Ayatana no GNOME (validada no ambiente): o clique
      no ícone SEMPRE abre o menu — não há sinal de clique-esquerdo para
      interceptar (por isso "clique alterna" virou item "Mostrar/Ocultar"
      no menu, que é 100% confiável). Label ao lado do ícone mostra o
      spot em BRL (R$/g, v8.4); título/tooltip mostra BRL + USD.
    * Menu da bandeja (Gtk, thread-safe via GLib.idle_add): Mostrar/Ocultar
      + Atualizar agora + Ver gráfico (mesmas entradas do menu da janela)
      + Sair. O menu da JANELA (botão direito) ganha "Minimizar p/ bandeja".
      Fechar/X continua encerrando (pedido do usuário: SÓ o item de menu
      minimiza). Flag de fuga --show inicia visível (debug). Se o Ayatana
      falhar por qualquer motivo, o app NUNCA quebra: loga e segue visível
      como antes, com o item de menu tornando-se no-op seguro.
  v8.4 (ESTA VERSAO, a pedido do usuário):
    * CORREÇÃO — label da BANDEJA agora em BRL (R$/g, "R$ 714,32/g",
      igual ao widget), não mais em USD. O USD só aparece no label se
      LITERALMENTE todos os fallbacks do BRL falharem (goldprice.dev +
      derivado USDxBRL + goldprice.org/BRL sem dado): aí mostra o USD
      temporário ("US$ 4.266,16") até o BRL voltar.
    * Tooltip/título da bandeja mantém USD+BRL mas INVERTE a ordem:
      BRL primeiro ("R$ 714,32/g · US$ 4,266.16").
    * Refresh da bandeja amarrado em TODO ciclo de poll (via
      _tray_refresh_soon no fim do _poll_once_impl) + tick de 5 s
      (_tray_refresh_tick) + _render: o valor da barra acompanha o
      widget periodicamente, como o usuário exigiu.
  v8.7 (ESTA VERSAO):
    * CÂMBIO · USDT/BRL: o campo visível deixa de usar dólar fiat e passa
      a cotar o par USDT/BRL (stablecoin) em exchanges, com valor
      "1 USDT = R$ ...". Cadeia: Binance bookTicker (api + espelho
      data-api) -> Bybit -> Bitget -> BitPreco; mid = (bid+ask)/2 ou
      (buy+sell)/2; cooldown por fonte; cache 24h; se TODAS caírem, "—"
      (nunca cai em fiat).
    * Histórico do clique: Binance klines -> Bybit -> CoinGecko
      (market_chart, precisão cheia) -> Bitget -> log local; o antigo
      gráfico USD/BRL fiat foi aposentado junto com o campo.
    * Fora do campo visível NADA muda: fetch_fx (USD/CNY, CNY/BRL) e as
      derivações de ouro BRL, China e cobre continuam fiat (escopo
      escolhido pelo usuário).
  Fonte principal do spot: goldprice.dev. Stdlib apenas (tkinter+urllib).
