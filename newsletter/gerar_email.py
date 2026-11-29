#!/usr/bin/env python3
"""Gerador dos e-mails das Agendas (Síndico, Agro, Indústria e BioGL).

Uso:
  python3 gerar_email.py --agenda sindico --eventos eventos.json --spec spec.json \
      --html email.html --texto email.txt

spec.json:
  {"nome": "Maria",            # opcional: primeiro nome do inscrito
   "data": "2026-11-30",       # data do envio (AAAA-MM-DD, horário de Brasília)
   "tipo": "lembretes",        # "lembretes" (diário) ou "semanal" (segunda-feira)
   "secoes": {"dia": [ids], "andamento": [ids], "semana": [ids],
              "d15": [ids], "d20": [ids], "proximas": [ids]}}

Opcional: "intro": "texto de abertura" (troca o texto padrão).
Opcional: "textos": {"proximas": {"rotulo": "...", "titulo": "...", "texto": "..."}}
para trocar o rótulo, o título ou o texto de uma seção.

Mostra só as seções com eventos, nesta ordem: dia, andamento, semana, d15, d20, proximas.
O e-mail sai em HTML de e-mail (tabelas e estilos inline, 600 px) e em texto puro.
"""
import argparse, datetime as dt, html, json

LARANJA, AMARELO, PRETO = "#D33100", "#F0BE00", "#141414"
TXT, TXT2, LINHA, FUNDO = "#1b1a19", "#575757", "#E2E0DE", "#F3F2F1"
FONT = "Montserrat,Arial,Helvetica,sans-serif"
SERIF = "'Source Serif 4',Georgia,'Times New Roman',serif"
MES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
MES3 = ["JAN", "FEV", "MAR", "ABR", "MAI", "JUN", "JUL", "AGO", "SET", "OUT", "NOV", "DEZ"]
SEM = ["segunda-feira", "terça-feira", "quarta-feira", "quinta-feira", "sexta-feira", "sábado", "domingo"]
VIAGEM = "Vai participar? Já solicite suas passagens aéreas e sua hospedagem."

AGENDAS = {
    "sindico": dict(
        kicker="MERCADO CONDOMINIAL · BRASIL", artigo="do", nome="Síndico",
        painel="https://thbarbosas.github.io/AgendaDoSindicoBrasil/", tally="https://tally.so/r/RWWDOJ",
        sub_painel="Feiras, congressos e encontros em todo o Brasil, com filtros por região, cidade e ano.",
        mudar="suas regiões", inscricao="inscrição",
        dia="Hoje é o dia. Prepare-se: confira o horário e o endereço, leve seus documentos e cartões de visita e saia com antecedência.",
        semana="Confirme a inscrição, o horário, o endereço e o deslocamento.",
        d15_extra=""),
    "agro": dict(
        kicker="AGRONEGÓCIO · BRASIL", artigo="do", nome="Agro",
        painel="https://thbarbosas.github.io/AgendaDoAgroBrasil/", tally="https://tally.so/r/9NNW9p",
        sub_painel="Feiras, exposições, congressos e dias de campo do agro em todo o Brasil, com filtros por região, segmento e ano.",
        mudar="suas regiões ou segmentos", inscricao="credenciamento",
        dia="Hora de se preparar: confira o credenciamento, o horário de abertura, o endereço e o material que você vai levar.",
        semana="Confirme o credenciamento, a agenda de visitas e a logística da viagem.",
        d15_extra=""),
    "industria": dict(
        kicker="INDÚSTRIA · BRASIL", artigo="da", nome="Indústria",
        painel="https://thbarbosas.github.io/AgendaDaIndustriaBrasil/", tally="https://tally.so/r/Ge6MBp",
        sub_painel="Feiras, congressos e encontros da indústria em todo o Brasil, com o potencial de GLP de cada evento.",
        mudar="suas regiões ou segmentos", inscricao="credenciamento",
        dia="Hora de se preparar: confirme o credenciamento ou o ingresso, leve documento com foto, veja o horário de abertura e como chegar, e separe o material da Supergasbras (apresentação do GLP, cartões e catálogo).",
        semana="Confirme o credenciamento, o deslocamento e a agenda de visitas.",
        d15_extra=""),
    "biogl": dict(
        kicker="BIOGL · GÁS LIQUEFEITO RENOVÁVEL · BRASIL", artigo="do", nome="BioGL",
        painel="https://thbarbosas.github.io/AgendaDoBioGLBrasil/", tally="https://tally.so/r/VpGra6",
        sub_painel="Feiras, fóruns e congressos onde o BioGL entra na conversa, em todo o Brasil.",
        mudar="suas regiões ou segmentos", inscricao="credenciamento",
        dia="É hora de se preparar: credencial ou ingresso em mãos, horário e endereço do local, material do BioGL (apresentação, certificado ISCC PLUS e cases), cartões de visita, celular carregado e a lista de empresas e contatos que você quer encontrar.",
        semana="Confirme passagens, hospedagem e credenciamento.",
        d15_extra=" Se já pediu, confira se estão confirmadas."),
}

e_ = html.escape
def d(s): return dt.date.fromisoformat(s)

ZW = "&#8288;"  # word joiner: impede o iPhone de transformar datas em links

def nolink(t):
    return t.replace(" de ", " de" + ZW + " ").replace(" a ", " a" + ZW + " ")

def quando(e):
    a, b = d(e["inicio"]), d(e.get("fim") or e["inicio"])
    if b == a:
        return f"{SEM[a.weekday()]}, {a.day} de {MES[a.month-1]} de {a.year}"
    if a.month == b.month:
        return f"de {a.day} a {b.day} de {MES[b.month-1]} de {b.year}"
    return f"de {a.day} de {MES[a.month-1]} a {b.day} de {MES[b.month-1]} de {b.year}"

def falta(e, hoje):
    n = (d(e["inicio"]) - hoje).days
    if n > 1: return f"faltam {n} dias"
    if n == 1: return "é amanhã"
    if n == 0: return "é hoje"
    return "acontecendo agora"

def botao(txt, url, cor=LARANJA, cor_txt="#ffffff"):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{cor}" style="border-radius:999px;">'
            f'<a href="{e_(url)}" target="_blank" style="display:inline-block;padding:11px 22px;font-family:{FONT};font-size:14px;'
            f'font-weight:700;color:{cor_txt};text-decoration:none;border-radius:999px;">{txt}</a></td></tr></table>')

def selo(txt, bg, cor, borda=None):
    return (f'<table role="presentation" cellpadding="0" cellspacing="0" border="0" style="display:inline-table;margin:0 6px 6px 0;"><tr>'
            f'<td bgcolor="{bg}" style="background:{bg};border:1px solid {borda or bg};border-radius:999px;padding:2px 9px;'
            f'font-family:{FONT};font-size:11px;font-weight:700;color:{cor};">{e_(txt)}</td></tr></table>')

def extras(agenda, e):
    """Linhas específicas de cada agenda: (rótulo, valor)."""
    out = []
    if e.get("segmentos"): out.append(("Segmentos", ", ".join(e["segmentos"])))
    if agenda == "industria":
        if e.get("potencial"): out.append(("Potencial de GLP", e["potencial"]))
        if e.get("glp"): out.append(("Onde o GLP entra", e["glp"]))
    if agenda == "biogl":
        if e.get("aderencia"): out.append(("Aderência ao BioGL", e["aderencia"]))
        if e.get("biogl"): out.append(("Como o BioGL entra", e["biogl"]))
    return out

def org_ok(e):
    o = (e.get("organizador") or "").strip()
    return o if o and not o.lower().startswith("consulte") else ""

def card(agenda, e, hoje):
    a = d(e["inicio"])
    preco = e.get("preco") or ("Gratuito" if e.get("gratuito") else "Consulte o site")
    selos = (selo("Gratuito", "#FFF4CC", TXT, AMARELO) if e.get("gratuito") else "")
    if "Construção" in (e.get("tags") or []): selos += selo("Construção", AMARELO, PRETO)
    resumo = (f'<p style="margin:6px 0 0;font-family:{SERIF};font-size:15px;line-height:1.5;color:{TXT2};">{e_(e["resumo"])}</p>'
              if e.get("resumo") else "")
    linhas = [("Quando", f"<strong>{nolink(e_(quando(e)))}</strong>"),
              ("Onde", f"<strong>{e_(e['cidade'])} · {e_(e['uf'])}</strong> — {e_(e.get('local') or 'local a confirmar')}"),
              ("Ingresso", e_(preco))]
    if org_ok(e): linhas.append(("Organização", e_(org_ok(e))))
    linhas += [(r, e_(v)) for r, v in extras(agenda, e)]
    meta = "<br>".join(f'<span style="color:{TXT2};">{r}:</span> {v}' for r, v in linhas)
    return f'''<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="border:1px solid {LINHA};border-radius:16px;margin:0 0 14px;background:#ffffff;">
<tr><td bgcolor="#ffffff" style="padding:16px;border-radius:16px;">
 <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr>
  <td width="72" valign="top" style="padding-right:14px;">
   <table role="presentation" width="72" cellpadding="0" cellspacing="0" border="0"><tr><td align="center" bgcolor="#FCEBE4" style="border-radius:14px;padding:10px 4px;font-family:{FONT};color:{LARANJA};">
    <div style="font-size:28px;line-height:28px;font-weight:800;">{a.day}</div>
    <div style="font-size:11px;font-weight:700;letter-spacing:1px;margin-top:4px;color:{LARANJA};">{MES3[a.month-1]}{ZW} {ZW}{str(a.year)[2:]}</div>
   </td></tr></table>
   <div style="font-family:{FONT};font-size:11px;font-weight:700;color:{TXT2};text-align:center;margin-top:6px;">{falta(e, hoje)}</div>
  </td>
  <td valign="top" style="font-family:{FONT};color:{TXT};">
   {('<div>' + selos + '</div>') if selos else ''}
   <div style="font-size:17px;line-height:1.3;font-weight:700;">{e_(e["nome"])}</div>
   {resumo}
   <p style="margin:10px 0 0;font-size:13px;line-height:1.6;color:{TXT};">{meta}</p>
   <div style="margin-top:12px;">{botao("Ver evento e inscrição", e["link"])}</div>
  </td>
 </tr></table>
</td></tr></table>'''

def defs_secoes(cfg):
    return {
        "dia": ("É HOJE", AMARELO, PRETO, "Chegou o dia do evento!", cfg["dia"], False),
        "andamento": ("ACONTECENDO AGORA", AMARELO, PRETO, "Em andamento", "Eventos que já começaram e ainda dá tempo de visitar.", False),
        "semana": ("NESTA SEMANA", LARANJA, "#ffffff", "É nesta semana", cfg["semana"], False),
        "d15": ("FALTAM 15 DIAS", LARANJA, "#ffffff", "Faltam 15 dias", "Ainda dá tempo de organizar a agenda e garantir a inscrição.", True),
        "d20": ("FALTAM 20 DIAS", PRETO, "#ffffff", "Faltam 20 dias", "Um bom momento para se inscrever e planejar a viagem com calma.", True),
        "proximas": ("PRÓXIMAS SEMANAS", PRETO, "#ffffff", "Nas próximas semanas", "Eventos que começam entre 8 e 30 dias. Vale reservar a data.", True),
    }

ORDEM = ["dia", "andamento", "semana", "d15", "d20", "proximas"]

def secao_html(agenda, cfg, chave, evs, hoje, txt=None):
    rot, cor, cor_t, titulo, texto, aviso = defs_secoes(cfg)[chave]
    if txt:
        rot, titulo, texto = txt.get("rotulo", rot), txt.get("titulo", titulo), txt.get("texto", texto)
    nota = ""
    if aviso:
        extra = cfg["d15_extra"] if chave == "d15" else ""
        nota = (f'<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="margin:0 0 14px;"><tr>'
                f'<td bgcolor="#FFF4CC" style="border-left:5px solid {AMARELO};border-radius:10px;padding:12px 14px;font-family:{FONT};'
                f'font-size:14px;line-height:1.5;color:{TXT};"><strong>{VIAGEM}{extra}</strong></td></tr></table>')
    return f'''<tr><td class="px" bgcolor="#ffffff" style="padding:8px 32px 6px;">
 <table role="presentation" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{cor}" style="background:{cor};border-radius:999px;padding:5px 12px;font-family:{FONT};font-size:11px;font-weight:800;letter-spacing:1.5px;color:{cor_t};line-height:16px;"><span style="color:{cor_t};">{rot}</span></td></tr></table>
 <h2 style="margin:12px 0 4px;font-family:{FONT};font-size:22px;line-height:1.25;font-weight:800;color:{TXT};">{titulo}</h2>
 <p style="margin:0 0 14px;font-family:{SERIF};font-size:16px;line-height:1.5;color:{TXT2};">{texto}</p>
 {nota}
 {"".join(card(agenda, e, hoje) for e in evs)}
</td></tr>'''

def gerar(agenda, eventos, spec):
    cfg = AGENDAS[agenda]
    EV = {e["id"]: e for e in eventos}
    hoje = d(spec["data"])
    titulo_ag = f"Agenda {cfg['artigo']} {cfg['nome']} Brasil"
    secs = {k: sorted([EV[i] for i in spec["secoes"].get(k, []) if i in EV], key=lambda e: e["inicio"]) for k in ORDEM}
    secs = {k: v for k, v in secs.items() if v}
    n = sum(len(v) for v in secs.values())
    nome = (spec.get("nome") or "").strip()
    saud = f"Olá, {e_(nome)}!" if nome else "Olá!"
    if spec.get("tipo") == "semanal":
        fim = hoje + dt.timedelta(days=6)
        data_txt = f"Agenda da semana · {hoje.day} de {MES[hoje.month-1]} a {fim.day} de {MES[fim.month-1]} de {fim.year}"
        intro = "Estes são os eventos da sua região para esta semana e as próximas. Confira os detalhes e garanta seu lugar."
    else:
        data_txt = f"Seus lembretes de eventos · {hoje.day} de {MES[hoje.month-1]} de {hoje.year}"
        intro = ("Separamos o evento da sua região que pede atenção agora." if n == 1 else
                 "Separamos os eventos da sua região que pedem atenção agora.")
    if spec.get("intro"): intro = e_(spec["intro"])
    preheader = "; ".join(f"{defs_secoes(cfg)[k][3]}: " + ", ".join(e["nome"] for e in v) for k, v in secs.items())[:180]
    corpo = "".join(secao_html(agenda, cfg, k, v, hoje, (spec.get("textos") or {}).get(k)) for k, v in secs.items())
    rodape = (f"Você recebe este e-mail porque se inscreveu na {titulo_ag} e aceitou o uso dos seus dados para esta agenda e seus lembretes (LGPD). "
              f"Para cancelar e apagar seus dados, responda este e-mail com a palavra <strong>CANCELAR</strong>. "
              f'Para mudar {cfg["mudar"]}, <a href="{cfg["tally"]}" style="color:{LARANJA};font-weight:700;">preencha de novo o formulário</a>.')
    page = f'''<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only"><meta name="supported-color-schemes" content="light only">
<meta name="format-detection" content="telephone=no,date=no,address=no,email=no,url=no"><meta name="x-apple-disable-message-reformatting"><title>{e_(titulo_ag)}</title>
<link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;700;800&family=Source+Serif+4:wght@400;600&display=swap" rel="stylesheet">
<style>:root{{color-scheme:light only;supported-color-schemes:light only}}
a[x-apple-data-detectors],u+#body a,#MessageViewBody a{{color:inherit!important;text-decoration:none!important;font-size:inherit!important;font-family:inherit!important;font-weight:inherit!important;line-height:inherit!important}}
@media (max-width:620px){{.wrap{{width:100%!important}}.px{{padding-left:18px!important;padding-right:18px!important}}}}</style>
</head>
<body id="body" style="margin:0;padding:0;background:{FUNDO};">
<div style="display:none;max-height:0;overflow:hidden;opacity:0;">{e_(preheader)}</div>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" bgcolor="{FUNDO}"><tr><td align="center" style="padding:24px 10px;">
<table role="presentation" class="wrap" width="600" cellpadding="0" cellspacing="0" border="0" bgcolor="#ffffff" style="width:600px;max-width:600px;background:#ffffff;border-radius:20px;overflow:hidden;">
 <tr><td bgcolor="{LARANJA}" class="px" style="padding:30px 32px 26px;font-family:{FONT};">
  <div style="font-size:11px;letter-spacing:2px;font-weight:700;color:#ffffff;opacity:.9;">{cfg["kicker"]}</div>
  <div style="margin-top:8px;font-size:32px;line-height:1.05;font-weight:800;color:{PRETO};">Agenda {cfg["artigo"]} <span style="color:#ffffff;">{cfg["nome"]}</span> Brasil</div>
  <div style="width:56px;height:5px;background:{AMARELO};border-radius:3px;margin:14px 0 12px;font-size:0;line-height:0;">&nbsp;</div>
  <div style="font-family:{SERIF};font-size:16px;color:#ffffff;">{nolink(data_txt)}</div>
 </td></tr>
 <tr><td class="px" bgcolor="#ffffff" style="padding:24px 32px 10px;font-family:{FONT};color:{TXT};">
  <p style="margin:0;font-size:18px;font-weight:700;">{saud}</p>
  <p style="margin:8px 0 0;font-family:{SERIF};font-size:16px;line-height:1.55;color:{TXT2};">{intro}</p>
 </td></tr>
 {corpo}
 <tr><td class="px" style="padding:10px 32px 28px;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0"><tr><td bgcolor="{FUNDO}" style="border-radius:16px;padding:20px;font-family:{FONT};">
   <div style="font-size:17px;font-weight:800;color:{TXT};">Veja a agenda completa</div>
   <p style="margin:4px 0 14px;font-family:{SERIF};font-size:15px;line-height:1.5;color:{TXT2};">{cfg["sub_painel"]}</p>
   {botao("Abrir a " + titulo_ag.replace(" Brasil", ""), cfg["painel"], AMARELO, PRETO)}
  </td></tr></table>
 </td></tr>
 <tr><td class="px" style="padding:20px 32px 26px;border-top:1px solid {LINHA};font-family:{FONT};font-size:12px;line-height:1.6;color:{TXT2};">
  {rodape}
  <br><br>Datas e preços podem mudar: confirme sempre no link de inscrição.
  <br>{titulo_ag} · desenvolvido por <strong style="color:{TXT};">Thiago Barbosa da Silva</strong>
 </td></tr>
</table>
</td></tr></table>
</body></html>'''
    # versão em texto puro (campo body do Gmail)
    t = [f"{titulo_ag.upper()}", data_txt, "", saud.replace("&#x27;", "'"), intro, ""]
    for k, v in secs.items():
        rot, _, _, titulo, texto, aviso = defs_secoes(cfg)[k]
        o = (spec.get("textos") or {}).get(k) or {}
        rot, texto = o.get("rotulo", rot), o.get("texto", texto)
        t += [f"== {rot} ==", texto]
        if aviso: t.append(VIAGEM.upper() + (cfg["d15_extra"].upper() if k == "d15" else ""))
        for e in v:
            t += ["", f"* {e['nome']} ({falta(e, hoje)})"]
            if e.get("resumo"): t.append(f"  {e['resumo']}")
            t += [f"  Quando: {quando(e)}", f"  Onde: {e['cidade']}/{e['uf']} — {e.get('local') or 'local a confirmar'}",
                  f"  Ingresso: {e.get('preco') or ('Gratuito' if e.get('gratuito') else 'Consulte o site')}"]
            if org_ok(e): t.append(f"  Organização: {org_ok(e)}")
            t += [f"  {r}: {v2}" for r, v2 in extras(agenda, e)]
            t.append(f"  Inscrição: {e['link']}")
        t.append("")
    t += [f"Agenda completa: {cfg['painel']}", "",
          f"Você recebe este e-mail porque se inscreveu na {titulo_ag} e aceitou o uso dos seus dados para esta agenda e seus lembretes (LGPD). "
          f"Para cancelar e apagar seus dados, responda este e-mail com a palavra CANCELAR. Para mudar {cfg['mudar']}, preencha de novo o formulário: {cfg['tally']}"]
    return page, "\n".join(t)

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--agenda", required=True, choices=AGENDAS)
    ap.add_argument("--eventos", required=True)
    ap.add_argument("--spec", required=True)
    ap.add_argument("--html", required=True)
    ap.add_argument("--texto", required=True)
    a = ap.parse_args()
    evs = json.load(open(a.eventos, encoding="utf-8"))["eventos"]
    spec = json.load(open(a.spec, encoding="utf-8"))
    page, txt = gerar(a.agenda, evs, spec)
    open(a.html, "w", encoding="utf-8").write(page)
    open(a.texto, "w", encoding="utf-8").write(txt)
    print(f"ok: {a.html} ({len(page)} bytes) e {a.texto}")
