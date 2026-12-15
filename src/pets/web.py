"""UI-objeto do ARA 531: carteirinha de vacinação veterinária dobrada,
com carimbos tortos, foto 3x4 de patinha e linhas pautadas."""
from __future__ import annotations

import html
import json

from .core import demo

CSS = """
*{box-sizing:border-box}body{margin:0;background:#7a5c3e;background-image:radial-gradient(#8a6a49 1px,transparent 1px);background-size:22px 22px;font-family:Georgia,serif;color:#3c2a18;padding:28px 14px}
.carteirinha{max-width:880px;margin:auto;background:#fdf6e3;border:3px solid #5b3a1e;border-radius:14px;box-shadow:0 18px 40px #0008;overflow:hidden}
.capa{background:#2e6f5e;color:#fdf6e3;padding:18px 26px;display:flex;gap:18px;align-items:center;border-bottom:4px dashed #fdf6e3}
.cruz{width:54px;height:54px;background:#fdf6e3;border-radius:50%;display:grid;place-items:center;font-size:34px;color:#b3402e;font-weight:bold}
.capa h1{margin:0;font-size:27px;letter-spacing:.5px}.capa p{margin:3px 0 0;font-style:italic;opacity:.9}
.miolo{display:grid;grid-template-columns:230px 1fr;gap:0}
.ficha{padding:22px;border-right:2px dashed #c9a86a;background:#fbf0d2}
.foto{width:150px;height:180px;margin:auto;background:#fff;border:2px solid #5b3a1e;display:grid;place-items:center;font-size:74px;transform:rotate(-2deg);box-shadow:3px 4px 0 #c9a86a}
.ficha h2{text-align:center;margin:14px 0 2px;font-size:26px}.ficha .raca{text-align:center;font-style:italic;margin:0 0 14px}
.linha{border-bottom:1px dotted #8a6d4b;padding:6px 2px;font-size:15px;display:flex;justify-content:space-between}
.linha b{font-variant:small-caps;color:#5b3a1e}
.registro{padding:22px 26px;background:repeating-linear-gradient(#fdf6e3,#fdf6e3 35px,#e8d9b0 36px)}
.registro h3{margin:0 0 6px;font-variant:small-caps;letter-spacing:1px;color:#2e6f5e}
table{width:100%;border-collapse:collapse;font-size:15px}
th{text-align:left;border-bottom:2px solid #5b3a1e;padding:6px 4px;font-variant:small-caps}
td{padding:9px 4px;border-bottom:1px dotted #c9a86a}
.carimbo{display:inline-block;border:2.5px solid currentColor;border-radius:6px;padding:1px 8px;font-weight:bold;text-transform:uppercase;font-size:12px;transform:rotate(-4deg);letter-spacing:1px}
.ok{color:#4d7c4d}.breve{color:#b97a1c}.venc{color:#b3402e}
.pets{display:flex;gap:10px;padding:14px 26px 0}
.pets button{font-family:inherit;font-size:16px;background:#fbf0d2;border:2px solid #5b3a1e;border-bottom:none;border-radius:10px 10px 0 0;padding:8px 20px;cursor:pointer}
.pets button.ativo{background:#fdf6e3;font-weight:bold;color:#2e6f5e}
.ferramenta{margin:0 26px 22px;border:2px dashed #2e6f5e;border-radius:10px;padding:16px 20px;background:#f4ecd2}
.ferramenta h3{margin-top:0;color:#2e6f5e;font-variant:small-caps}
label{font-size:14px;margin-right:12px}input,select{font-family:inherit;font-size:15px;padding:5px 8px;border:1.5px solid #8a6d4b;border-radius:6px;background:#fffdf4}
button.calc{font-family:inherit;background:#2e6f5e;color:#fdf6e3;border:none;border-radius:8px;padding:8px 18px;font-size:15px;cursor:pointer}
#resultado{font-size:17px;margin-top:12px}
.rodape{padding:12px 26px;background:#fbf0d2;border-top:2px dashed #c9a86a;font-size:13.5px;font-style:italic}
@media(max-width:640px){.miolo{grid-template-columns:1fr}.ficha{border-right:none}}
"""

JS = """
const dados=JSON.parse(document.getElementById('dados').textContent);
let atual=0;
function carimbo(v){const c=v.estado==='vencida'?'venc':(v.estado==='vence em breve'?'breve':'ok');
 const t=v.estado==='vencida'?('vencida há '+(-v.dias)+' d'):('reforço em '+v.dias+' d');
 return '<span class="carimbo '+c+'">'+t+'</span>'}
function mostrar(i){atual=i;const p=dados.pets[i];
 document.querySelectorAll('.pets button').forEach((b,j)=>b.classList.toggle('ativo',j===i));
 document.getElementById('nome').textContent=p.nome;
 document.getElementById('raca').textContent=p.raca+' · '+p.especie;
 document.getElementById('nasc').textContent=p.nascimento;
 document.getElementById('idade').textContent=p.idade;
 document.getElementById('peso').textContent=p.peso_kg.toFixed(1).replace('.',',')+' kg';
 document.getElementById('castrado').textContent=p.castrado?'sim':'não';
 document.getElementById('completude').textContent=p.completude_pct+'%';
 document.getElementById('patinha').textContent=p.especie==='gato'?'🐱':'🐶';
 let linhas=p.vacinas.concat(p.cuidados).map(v=>'<tr><td><b>'+v.nome+'</b></td><td>'+v.aplicada+'</td><td>'+v.proxima+'</td><td>'+carimbo(v)+'</td></tr>').join('');
 if(p.faltando.length)linhas+='<tr><td colspan="4" class="venc">⚠ sem registro: '+p.faltando.join(', ')+'</td></tr>';
 document.getElementById('vacinas').innerHTML=linhas;
 document.getElementById('racao').textContent=p.racao.gramas_dia+' g/dia em '+p.racao.refeicoes+' refeições de '+p.racao.por_refeicao_g+' g · água ≈ '+p.racao.agua_ml_dia+' ml/dia';}
async function calcular(ev){ev.preventDefault();
 const corpo={peso_kg:parseFloat(document.getElementById('peso-in').value),
  especie:document.getElementById('especie-in').value,
  meses:parseInt(document.getElementById('meses-in').value),
  castrado:document.getElementById('castrado-in').checked};
 const r=await fetch('/api/racao',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(corpo)});
 const j=await r.json();
 document.getElementById('resultado').textContent=r.ok?
  ('🍽 '+j.gramas_dia+' g/dia ('+j.refeicoes+' × '+j.por_refeicao_g+' g) · fase '+j.fase+' · água ≈ '+j.agua_ml_dia+' ml/dia'):
  ('Erro: '+j.erro);}
mostrar(0);
"""


def pagina() -> str:
    r = demo()
    botoes = "".join(
        f'<button onclick="mostrar({i})">{html.escape(p["nome"])}</button>'
        for i, p in enumerate(r["pets"]))
    dados = json.dumps(r, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 531 · Pets — carteirinha de vacinação</title><style>{CSS}</style></head>
<body><main class="carteirinha">
<header class="capa"><div class="cruz">✚</div><div>
<h1>Carteirinha de Vacinação</h1>
<p>ARA 531 · Pets — cuidados, vacinas e rotina, tudo nesta máquina</p></div></header>
<nav class="pets">{botoes}</nav>
<section class="miolo">
<aside class="ficha"><div class="foto" id="patinha">🐶</div>
<h2 id="nome"></h2><p class="raca" id="raca"></p>
<div class="linha"><b>Nascimento</b><span id="nasc"></span></div>
<div class="linha"><b>Idade</b><span id="idade"></span></div>
<div class="linha"><b>Peso</b><span id="peso"></span></div>
<div class="linha"><b>Castrado</b><span id="castrado"></span></div>
<div class="linha"><b>Carteira</b><span id="completude"></span></div>
<div class="linha"><b>Ração</b><span id="racao"></span></div></aside>
<div class="registro"><h3>Registro de vacinas e cuidados · {r["data"]}</h3>
<table><thead><tr><th>Vacina / cuidado</th><th>Aplicada</th><th>Reforço</th><th>Carimbo</th></tr></thead>
<tbody id="vacinas"></tbody></table>
<p style="font-style:italic">Carimbo verde: em dia · âmbar: vence em até 30 dias · vermelho: vencida.</p>
</div></section>
<section class="ferramenta"><h3>Calculadora de ração (estimativa)</h3>
<form onsubmit="calcular(event)">
<label>Peso (kg) <input id="peso-in" type="number" step="0.1" min="0.1" value="12.4" required></label>
<label>Espécie <select id="especie-in"><option>cachorro</option><option>gato</option></select></label>
<label>Idade (meses) <input id="meses-in" type="number" min="0" value="33" required></label>
<label><input id="castrado-in" type="checkbox" checked> castrado</label>
<button class="calc" type="submit">Calcular</button></form>
<div id="resultado"></div></section>
<footer class="rodape">⚕ Esta carteirinha organiza datas e estimativas locais — não substitui o
veterinário, que define vacinas, doses e dieta do seu pet. Nenhum dado sai de 127.0.0.1:5310.</footer>
</main>
<script id="dados" type="application/json">{dados}</script>
<script>{JS}</script></body></html>
"""
