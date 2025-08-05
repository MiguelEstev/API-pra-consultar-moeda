import tkinter as tk
from tkinter import ttk
from tkcalendar import DateEntry
import requests 
import pandas as pd
from tkinter.filedialog import askopenfilename
from datetime import datetime
import numpy as np
import pygame
from PIL import Image, ImageTk  # Para carregar imagens PNG

# Inicializa o mixer do pygame
pygame.mixer.init()

# Variável para controlar se a música está pausada ou não
musica_pausada = False

def pausar_despausar():
    global musica_pausada
    if musica_pausada:
        pygame.mixer.music.unpause()  # Despausa a música
        botao_pausar.config(image=som_ligado_img)  # Muda para o ícone de som ligado
    else:
        pygame.mixer.music.pause()  # Pausa a música
        botao_pausar.config(image=som_mutado_img)  # Muda para o ícone de som mutado
    musica_pausada = not musica_pausada  # Alterna o estado da variável


def ajustar_volume(valor):
    volume = float(valor) / 100  # Converte para escala de 0.0 a 1.0
    pygame.mixer.music.set_volume(volume)



requisicao = requests.get('https://economia.awesomeapi.com.br/json/all')
dicionario_moedas = requisicao.json()
print(dicionario_moedas)

lista_moedas = list(dicionario_moedas.keys())


def pegar_cotacao():
    moeda = combobox_selecionarmoeda.get()
    data_cotacao = calendario_moeda.get()
    ano = data_cotacao[-4:]
    mes = data_cotacao[3:5]
    dia = data_cotacao[:2]
    link = f'https://economia.awesomeapi.com.br/json/daily/{moeda}-BRL/?start_date={ano}{mes}{dia}&end_date={ano}{mes}{dia}'
    requisicao_moeda = requests.get(link)
    cotacao = requisicao_moeda.json()
    valor_moeda = cotacao[0]['bid']
    label_textocotacao['text']  = f"A cotação da moeda {moeda} no dia {data_cotacao} foi de R${valor_moeda}"

def selecionar_arquivo():
    caminhoarquivo = askopenfilename(title='Selecione o arquivo de moeda')
    var_caminhoarquivo.set(caminhoarquivo)
    if caminhoarquivo:
        label_arquivo_selecionado['text'] = f'Arquivo selecionado: {caminhoarquivo}'
    

def atualizar_cotacoes():
    try:
        df = pd.read_excel(var_caminhoarquivo.get())
        data_inicial = calendario_datainicial.get()
        moedas = df.iloc[:,0]
        data_final = calendario_datafinal.get()
        ano_inicial = data_inicial[-4:]
        mes_inicial = data_inicial[3:5]
        dia_inicial = data_inicial[:2]

        ano_final = data_final[-4:]
        mes_final = data_final[3:5]
        dia_final = data_final[:2]
        for moeda in moedas:
            link = f'https://economia.awesomeapi.com.br/json/daily/{moeda}-BRL/?start_date={ano_inicial}{mes_inicial}{dia_inicial}&end_date={ano_final}{mes_final}{dia_final}'
            requisicao_moeda =requests.get(link)
            cotacoes = requisicao_moeda.json()
            for cotacao in cotacoes:
                timestamp = int(cotacao['timestamp'])
                bid = float(cotacao['bid'])
                data = datetime.fromtimestamp(timestamp)
                data = data.strftime('%d/%m/%Y')
                if data not in df:
                    df[data] = np.nan
                
                df.loc[df.iloc[:, 0] == moeda, data] = bid
        df.to_excel('Teste.xlsx')
        label_atualizarcotacoes['text'] = 'Arquivo Atualizado com Sucesso'
    
    except:
        label_atualizarcotacoes['text'] = 'Selecione um arquivo no formato correto'





janela = tk.Tk()

janela.title('Ferramenta de cotação de moedas')

label_cotacaomoeda = tk.Label(text="Cotação de 1 moeda especifica", borderwidth=2, relief='solid').grid(row=0, column=0,padx=10,pady=10,sticky='nswe', columnspan=3)

label_selecionar_moeda = tk.Label(text="Selecionar moeda", borderwidth=2, relief='solid', anchor='e').grid(row=1, column=0,padx=10,pady=10,sticky='nswe', columnspan=2)

label_selecionar_dia = tk.Label(text="Selecione o dia que deseja pegar a cotação", borderwidth=2, relief='solid', anchor='e').grid(row=2, column=0,padx=10,pady=10,sticky='nswe', columnspan=2)

label_cotavariasmoedas = tk.Label(text="Cotação de varias moedas", borderwidth=2, relief='solid').grid(row=4, column=0,padx=10,pady=10,sticky='nswe', columnspan=3)

label_textocotacao = tk.Label(text='')
label_textocotacao.grid(row=3, column=0, columnspan=2, padx=10,pady=10, sticky='news')
botao_pegarcotacao = tk.Button(text='Pegar Cotação', command=pegar_cotacao).grid(row=3,column=2, padx=10, pady=10, sticky="news")

combobox_selecionarmoeda = ttk.Combobox(values= lista_moedas)
combobox_selecionarmoeda.grid(row=1, column=2, padx=10, pady=10, sticky='nsew')

calendario_moeda = DateEntry(year=2025, locale= 'pt_br')
calendario_moeda.grid(row=2, column=2, padx=10, pady=10, sticky='news')

var_caminhoarquivo = tk.StringVar()


label_selecionar_arquivo = tk.Label(text="Insira um arquivo excel com as Moedas da coluna A").grid(row=5, column=0, columnspan=2, padx=10, pady=10, sticky='news')

botao_selecionar_arquivo = tk.Button(text='Clique Para Selecionar', command=selecionar_arquivo).grid(row=5, column=2, padx=10, pady=10, sticky='news')


label_arquivo_selecionado  = tk.Label(text='Nenhum Arquivo Selecionado', anchor='e')
label_arquivo_selecionado.grid(row=6, column=0, columnspan=3, padx=10, pady=10, sticky='news')


label_data_inicial = tk.Label(text="Data inicial")
label_data_inicial.grid(row=7, column=0, padx=10,pady=10, sticky="news")
label_data_final = tk.Label(text="Data final")
label_data_final.grid(row=8, column=0, padx=10,pady=10, sticky="news")

calendario_datainicial = DateEntry(year= 2025, locale='pt_br')
calendario_datainicial.grid(row=7, column=1, padx=10,pady=10, sticky="news")
calendario_datafinal = DateEntry(year=2025, locale='pt_br')
calendario_datafinal.grid(row=8, column=1, padx=10,pady=10, sticky="news")


botao_atualizarcotacoes = tk.Button(text='Atualizar cotações', command=atualizar_cotacoes).grid(row=9, column=0, padx=10, pady=10,sticky='news')
label_atualizarcotacoes = tk.Label(text='')
label_atualizarcotacoes.grid(row=9, column=1, columnspan=2, padx=10, pady=10, sticky='news')

botao_fechar = tk.Button(text='Fechar', command=janela.quit).grid(row=10, column=2,padx=10, pady=10, sticky='news')

# Carrega as imagens dos botões (ajuste os caminhos conforme necessário)
som_ligado = Image.open("c:/Users/migue/Pictures/Saved Pictures/som ligado.png").resize((30, 30))
som_mutado = Image.open("c:/Users/migue/Pictures/Saved Pictures/som desligado.png").resize((30, 30))

som_ligado_img = ImageTk.PhotoImage(som_ligado)
som_mutado_img = ImageTk.PhotoImage(som_mutado)

pygame.mixer.music.load("c:/Users/migue/Musica calma fnaf.mp3")
pygame.mixer.music.play(-1)  # Loop infinito
botao_pausar = tk.Button(janela, image=som_ligado_img, command=pausar_despausar, bd=0)
botao_pausar.grid(row=9, column=3, padx=5, pady=(0,0),sticky='news')
slider_volume = tk.Scale(janela, from_=0, to=100, orient="horizontal", command=ajustar_volume)
slider_volume.set(50)  # Volume inicial em 50%
slider_volume.grid(row=10, column=3, padx=5, pady=(0,0),sticky='news')

janela.mainloop()