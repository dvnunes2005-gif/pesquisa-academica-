"""
Pesquisa Acadêmica — versão com interface gráfica (Kivy)
Busca em arXiv, Semantic Scholar e CrossRef.
"""

import threading
import textwrap
import xml.etree.ElementTree as ET

import requests
from kivy.app import App
from kivy.clock import mainthread
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.scrollview import ScrollView
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput


def buscar_arxiv(termo, max_resultados=5):
    url = "http://export.arxiv.org/api/query"
    params = {"search_query": f"all:{termo}", "start": 0, "max_results": max_resultados}
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
    except Exception as e:
        return [{"fonte": "arXiv", "titulo": f"Erro: {e}", "autores": "", "ano": "", "resumo": "", "link": ""}]

    ns = {"atom": "http://www.w3.org/2005/Atom"}
    root = ET.fromstring(r.text)
    resultados = []
    for entry in root.findall("atom:entry", ns):
        titulo = entry.find("atom:title", ns).text.strip().replace("\n", " ")
        resumo = entry.find("atom:summary", ns).text.strip().replace("\n", " ")
        link = entry.find("atom:id", ns).text.strip()
        autores = [a.find("atom:name", ns).text for a in entry.findall("atom:author", ns)]
        publicado = entry.find("atom:published", ns).text[:10]
        resultados.append({
            "fonte": "arXiv", "titulo": titulo, "autores": ", ".join(autores),
            "ano": publicado, "resumo": resumo, "link": link,
        })
    return resultados


def buscar_semantic_scholar(termo, max_resultados=5):
    url = "https://api.semanticscholar.org/graph/v1/paper/search"
    params = {"query": termo, "limit": max_resultados, "fields": "title,abstract,authors,year,url"}
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        dados = r.json().get("data", [])
    except Exception as e:
        return [{"fonte": "Semantic Scholar", "titulo": f"Erro: {e}", "autores": "", "ano": "", "resumo": "", "link": ""}]

    resultados = []
    for item in dados:
        autores = ", ".join(a.get("name", "") for a in item.get("authors", []))
        resultados.append({
            "fonte": "Semantic Scholar", "titulo": item.get("title", "(sem título)"),
            "autores": autores, "ano": item.get("year", "?"),
            "resumo": item.get("abstract") or "", "link": item.get("url", ""),
        })
    return resultados


def buscar_crossref(termo, max_resultados=5):
    url = "https://api.crossref.org/works"
    params = {"query": termo, "rows": max_resultados}
    try:
        r = requests.get(url, params=params, timeout=15)
        r.raise_for_status()
        itens = r.json().get("message", {}).get("items", [])
    except Exception as e:
        return [{"fonte": "CrossRef", "titulo": f"Erro: {e}", "autores": "", "ano": "", "resumo": "", "link": ""}]

    resultados = []
    for item in itens:
        titulo = item.get("title", ["(sem título)"])[0]
        autores = ", ".join(
            f"{a.get('given', '')} {a.get('family', '')}".strip() for a in item.get("author", [])
        )
        ano = "?"
        if "published" in item:
            partes = item["published"].get("date-parts", [[None]])[0]
            ano = partes[0] if partes else "?"
        resultados.append({
            "fonte": "CrossRef", "titulo": titulo,
            "autores": autores or "(autores não informados)", "ano": ano,
            "resumo": "", "link": item.get("URL", ""),
        })
    return resultados


class PesquisaApp(App):
    def build(self):
        self.title = "Pesquisa Acadêmica"
        raiz = BoxLayout(orientation="vertical", padding=10, spacing=10)

        linha_busca = BoxLayout(orientation="horizontal", size_hint=(1, 0.08), spacing=5)
        self.campo_termo = TextInput(hint_text="Digite o termo de busca", multiline=False)
        self.fonte_spinner = Spinner(
            text="Todas", values=("Todas", "arXiv", "Semantic Scholar", "CrossRef"),
            size_hint=(0.35, 1),
        )
        botao_buscar = Button(text="Buscar", size_hint=(0.2, 1))
        botao_buscar.bind(on_press=self.iniciar_busca)
        linha_busca.add_widget(self.campo_termo)
        linha_busca.add_widget(self.fonte_spinner)
        linha_busca.add_widget(botao_buscar)
        raiz.add_widget(linha_busca)

        self.status = Label(text="Digite um termo e toque em Buscar.", size_hint=(1, 0.06))
        raiz.add_widget(self.status)

        scroll = ScrollView()
        self.resultado_box = BoxLayout(orientation="vertical", size_hint_y=None, spacing=15, padding=10)
        self.resultado_box.bind(minimum_height=self.resultado_box.setter("height"))
        scroll.add_widget(self.resultado_box)
        raiz.add_widget(scroll)

        return raiz

    def iniciar_busca(self, instance):
        termo = self.campo_termo.text.strip()
        if not termo:
            self.status.text = "Digite um termo primeiro."
            return
        self.status.text = "Buscando, aguarde..."
        self.resultado_box.clear_widgets()
        thread = threading.Thread(target=self.executar_busca, args=(termo,))
        thread.start()

    def executar_busca(self, termo):
        fonte = self.fonte_spinner.text
        resultados = []
        if fonte in ("Todas", "arXiv"):
            resultados += buscar_arxiv(termo)
        if fonte in ("Todas", "Semantic Scholar"):
            resultados += buscar_semantic_scholar(termo)
        if fonte in ("Todas", "CrossRef"):
            resultados += buscar_crossref(termo)
        self.mostrar_resultados(resultados)

    @mainthread
    def mostrar_resultados(self, resultados):
        self.resultado_box.clear_widgets()
        if not resultados:
            self.status.text = "Nenhum resultado encontrado."
            return
        self.status.text = f"{len(resultados)} resultado(s) encontrado(s)."
        for r in resultados:
            texto = (
                f"[b]({r['fonte']}) {r['titulo']}[/b]\n"
                f"Autores: {r['autores']}\n"
                f"Ano: {r['ano']}\n"
                f"{textwrap.shorten(r['resumo'] or '(sem resumo)', 400)}\n"
                f"[color=3366cc]{r['link']}[/color]"
            )
            label = Label(
                text=texto, markup=True, size_hint_y=None, halign="left",
                valign="top", text_size=(self.resultado_box.width - 20, None),
            )
            label.bind(texture_size=lambda inst, val: setattr(inst, "height", val[1] + 10))
            self.resultado_box.add_widget(label)


if __name__ == "__main__":
    PesquisaApp().run()
