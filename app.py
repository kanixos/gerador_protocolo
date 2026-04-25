import streamlit as st
import pandas as pd
import os
import datetime
import streamlit.components.v1 as components
import gspread
import base64
from oauth2client.service_account import ServiceAccountCredentials
from string import Template

CSV_FILE = "banco_protocolos.csv"

def get_base64_image(image_path):
    with open(image_path, "rb") as file:
        return base64.b64encode(file.read()).decode()
URL_PLANILHA = "https://docs.google.com/spreadsheets/d/1yzNpOdsl-Njz26Pdsqs_ncj_Fm49DKfo4zqNtepX3_A/edit?usp=sharing" 
COLUMNS = ["PORTARIA", "PROCESSO", "ASSUNTO", "SERVIDOR", "SECRETARIA", "CPF", "TELEFONE", "LOGRADOURO", "BAIRRO", "COMPLEMENTO", "CIDADE", "INFOS"]

def load_data():
    if not os.path.exists(CSV_FILE):
        df = pd.DataFrame(columns=COLUMNS)
        df.to_csv(CSV_FILE, index=False)
        return df
    try:
        df = pd.read_csv(CSV_FILE)
        # Garantir que todas as colunas necessárias existam
        for col in COLUMNS:
            if col not in df.columns:
                df[col] = ""
        return df
    except Exception as e:
        st.error(f"Erro ao ler o arquivo CSV: {e}")
        return pd.DataFrame(columns=COLUMNS)

def get_next_processo(df):
    current_year = datetime.datetime.now().year
    max_num = 0
    if not df.empty and "PROCESSO" in df.columns:
        for val in df["PROCESSO"].dropna():
            val_str = str(val).strip()
            if "/" in val_str:
                parts = val_str.split("/")
                if len(parts) == 2:
                    try:
                        num = int(parts[0])
                        year = int(parts[1])
                        if year == current_year and num > max_num:
                            max_num = num
                    except ValueError:
                        pass
    return f"{(max_num + 1):03d}/{current_year}"

def main():
    st.set_page_config(page_title="Gerador de Protocolos", page_icon="🏛️", layout="wide")
    
    # Efeito Glassmorphism e Tema
    st.markdown("""
        <style>
            .stApp {
                background: linear-gradient(135deg, #0A1931 0%, #150E56 100%);
            }
            .glass-header {
                background: rgba(255, 255, 255, 0.05);
                backdrop-filter: blur(10px);
                -webkit-backdrop-filter: blur(10px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 15px;
                margin-bottom: 20px;
                display: flex;
                align-items: center;
                box-shadow: 0 4px 15px rgba(0,0,0,0.2);
            }
            div[data-testid="stForm"] {
                background: rgba(255, 255, 255, 0.05);
                backdrop-filter: blur(15px);
                -webkit-backdrop-filter: blur(15px);
                border: 1px solid rgba(255, 255, 255, 0.1);
                border-radius: 12px;
                padding: 15px;
                box-shadow: 0 8px 32px rgba(0,0,0,0.3);
            }
            div[data-baseweb="input"] > div, div[data-baseweb="select"] > div {
                background: rgba(255, 255, 255, 0.05) !important;
                border: 1px solid rgba(255, 255, 255, 0.2) !important;
            }
            p, h1, h2, h3, h4, h5, h6, label, .stMarkdown {
                color: #e2e8f0 !important;
            }
        </style>
    """, unsafe_allow_html=True)

    if os.path.exists("logo.png"):
        header_logo = f"data:image/png;base64,{get_base64_image('logo.png')}"
    elif os.path.exists("logo.jpg"):
        header_logo = f"data:image/jpeg;base64,{get_base64_image('logo.jpg')}"
    else:
        header_logo = "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Bras%C3%A3o_de_Ros%C3%A1rio_Maranh%C3%A3o.jpg/150px-Bras%C3%A3o_de_Ros%C3%A1rio_Maranh%C3%A3o.jpg"
            
    st.markdown(f"""
    <div class="glass-header">
        <img src="{header_logo}" style="height: 70px; margin-right: 20px;">
        <div>
            <h2 style='margin: 0; padding: 0; color: #4FC3F7 !important;'>Gerador de Protocolos e Requerimentos</h2>
            <p style='margin: 0; padding: 0; color: #b0bec5 !important; font-size: 15px;'>Prefeitura Municipal de Rosário - MA</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    df = load_data()

    col_form, col_preview = st.columns([1.1, 1.3])

    with col_form:
        with st.form("protocol_form"):
            st.markdown("<h4 style='margin-bottom: 20px;'>Preencha os Dados do Processo</h4>", unsafe_allow_html=True)
            c1, c2 = st.columns([2, 1])
            servidor = c1.text_input("Requerente")
            cpf = c2.text_input("CPF / CNPJ")
            
            c3, c4, c5 = st.columns([1, 1, 1])
            telefone = c3.text_input("Telefone")
            secretaria = c4.selectbox("Destino", ["SEMED", "SEMUS", "SEMUSC", "SEAGRI", "SEMAD", "SINFRA", "SEMAS", "PGM"])
            assunto = c5.text_input("Assunto")
            
            st.markdown("<hr style='border-top: 1px dashed rgba(255,255,255,0.2); margin: 10px 0;'>", unsafe_allow_html=True)
            c6, c7, c8 = st.columns([2, 1, 1])
            logradouro = c6.text_input("Logradouro")
            bairro = c7.text_input("Bairro")
            cidade = c8.text_input("Cidade", value="Rosário - MA")
            
            c9, c10 = st.columns([1, 2])
            complemento = c9.text_input("Complemento")
            infos = c10.text_input("Informações Complementares")
            
            st.markdown("<br>", unsafe_allow_html=True)
            submitted = st.form_submit_button("Gerar e Salvar Documentos")

        if URL_PLANILHA:
            st.markdown(f"""
            <div style="background: rgba(255,255,255,0.05); backdrop-filter: blur(5px); border: 1px solid rgba(255,255,255,0.1); border-radius: 8px; padding: 12px; margin-top: 15px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                <a href="{URL_PLANILHA}" target="_blank" style="color: #4fc3f7; text-decoration: none; font-weight: bold; font-size: 15px;">📊 Acessar Planilha de Controle Geral</a>
            </div>
            """, unsafe_allow_html=True)

    if submitted:
        if not servidor or not assunto:
            st.error("Por favor, preencha pelo menos o Nome do Requerente e o Assunto.")
        else:
            processo = get_next_processo(df)
            portaria = len(df) + 1
            
            new_row = {
                "PORTARIA": portaria,
                "PROCESSO": processo,
                "ASSUNTO": assunto,
                "SERVIDOR": servidor,
                "SECRETARIA": secretaria,
                "CPF": cpf,
                "TELEFONE": telefone,
                "LOGRADOURO": logradouro,
                "BAIRRO": bairro,
                "COMPLEMENTO": complemento,
                "CIDADE": cidade,
                "INFOS": infos
            }
            new_df = pd.DataFrame([new_row])
            df = pd.concat([df, new_df], ignore_index=True)
            df.to_csv(CSV_FILE, index=False)
            
            gsalvo_msg = ""
            if URL_PLANILHA != "":
                if os.path.exists("credenciais.json"):
                    try:
                        scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]
                        creds = ServiceAccountCredentials.from_json_keyfile_name("credenciais.json", scope)
                        client = gspread.authorize(creds)
                        
                        sheet = client.open_by_url(URL_PLANILHA).sheet1
                        if not sheet.get_all_values():
                            sheet.append_row(["Nº DO PROCESSO", "SERVIDOR", "ASSUNTO", "SECRETARIA", "CPF", "TELEFONE", "LOGRADOURO", "BAIRRO", "COMPLEMENTO", "CIDADE", "INFOS COMPLEMENTARES"])
                            
                        linha = [processo, servidor, assunto, secretaria, cpf, telefone, logradouro, bairro, complemento, cidade, infos]
                        sheet.append_row(linha)
                        gsalvo_msg = " e sincronizado no Google Sheets!"
                    except Exception as e:
                        gsalvo_msg = f" (⚠️ Erro no Google Sheets: {e})"
                else:
                    gsalvo_msg = " (⚠️ Arquivo 'credenciais.json' não encontrado!)"
            
            
            # --- GERAÇÃO DOS TEMPLATES HTML ---
            logo_src = "https://upload.wikimedia.org/wikipedia/commons/thumb/c/cd/Bras%C3%A3o_de_Ros%C3%A1rio_Maranh%C3%A3o.jpg/150px-Bras%C3%A3o_de_Ros%C3%A1rio_Maranh%C3%A3o.jpg"
            if os.path.exists("logo.png"):
                logo_src = f"data:image/png;base64,{get_base64_image('logo.png')}"
            elif os.path.exists("logo.jpg"):
                logo_src = f"data:image/jpeg;base64,{get_base64_image('logo.jpg')}"

            hoje = datetime.datetime.now()
            d = f"{hoje.day:02d}"
            m = f"{hoje.month:02d}"
            y = str(hoje.year)
            meses = ["", "Janeiro", "Fevereiro", "Março", "Abril", "Maio", "Junho", "Julho", "Agosto", "Setembro", "Outubro", "Novembro", "Dezembro"]
            m_texto = meses[hoje.month]

            html_tpl = Template("""
            <!DOCTYPE html>
            <html>
            <head>
                <meta charset="utf-8">
                <title>Protocolo $processo</title>
                <style>
                    @import url('https://fonts.googleapis.com/css2?family=Open+Sans:wght@400;700&display=swap');
                    body { font-family: 'Open Sans', Arial, sans-serif; background: #e0e0e0; margin: 0; padding: 20px; }
                    * { box-sizing: border-box; }
                    .page {
                        width: 210mm; min-height: 297mm;
                        padding: 15mm; margin: 10px auto;
                        background: white; border: 1px solid #ccc;
                        box-shadow: 0 0 5px rgba(0,0,0,0.1);
                    }
                    .text-center { text-align: center; }
                    header { text-align: center; margin-bottom: 20px; font-size: 11pt; line-height: 1.3;}
                    .brasao { max-height: 80px; margin-bottom: 5px; }
                    
                    .print-btn {
                        position: fixed; top: 10px; right: 20px;
                        padding: 10px 20px; background: #4CAF50; color: white;
                        border: none; border-radius: 4px; font-size: 14pt; cursor: pointer;
                        z-index: 1000; box-shadow: 0 4px 6px rgba(0,0,0,0.3);
                    }
                    .print-btn:hover { background: #45a049; }
                    
                    @media print {
                        body { background: white; margin: 0; padding: 0; }
                        .page { 
                            margin: 0; border: none; box-shadow: none; width: 100%; min-height: 100vh;
                            page-break-after: always; padding: 10mm;
                        }
                        .print-btn { display: none !important; }
                    }

                    /* --- T1: FOLHA DE DESPACHO --- */
                    .t1-title { text-transform: uppercase; text-decoration: underline; font-weight: bold; font-size: 14pt; margin: 20px 0; }
                    .t1-table { width: 100%; border-collapse: collapse; border: 2px solid black; }
                    .t1-table td { border: 1px solid black; vertical-align: top; }
                    .t1-col-left { width: 65%; }
                    .t1-col-right { width: 35%; }
                    .t1-lines { border-bottom: 1px solid black; height: 35px; width: 100%; }

                    /* --- T2: CAPA DE PROCESSO --- */
                    .t2-header { font-size: 13pt; text-transform: uppercase; font-weight: bold; margin-bottom: 20px; margin-top: 10px;}
                    .t2-sec { margin-top: 40px; margin-left: 20px; font-size: 12pt; }
                    .t2-box { border: 2px solid black; margin-top: 10px; min-height: 500px; padding: 8px; }
                    .t2-grid { display: grid; grid-template-columns: 1fr 1fr; border: 1px solid black; margin-bottom: 10px; }
                    .t2-cell { border: 1px solid black; padding: 12px; font-size: 11pt; min-height: 80px; }
                    .t2-cell.full { grid-column: span 2; }
                    
                    /* --- T3: FORMULARIO --- */
                    .t3-header { display: flex; align-items: center; justify-content: space-between; margin-bottom: 20px;}
                    .t3-header img { max-height: 80px; }
                    .t3-header-text { flex-grow: 1; text-align: left; padding-left: 15px; font-weight: bold; font-size: 10pt;}
                    .t3-title { font-weight: bold; font-size: 13pt; margin-bottom: 5px; }
                    .t3-grid { display: grid; grid-template-columns: 1fr 1fr; }
                    .t3-grid3 { display: grid; grid-template-columns: 2fr 1fr 1fr; }
                    .t3-cell { border: 1px solid black; padding: 5px; font-size: 10pt; min-height: 40px; }
                    .t3-label { font-weight: bold; display: block; font-size: 8pt; margin-bottom: 3px; }
                    .t3-bodybox { border: 2px solid black; }
                    .t3-footer { text-align: center; margin-top: 20px; font-size: 10pt; }
                    .t3-assinatura { border-top: 1px solid black; width: 60%; margin: 30px auto 10px auto; }
                    .t3-dashed { border-top: 2px dashed #666; margin: 30px 0; }
                    
                    .t3-proto-box { border: 2px solid black; margin-top: 10px; }
                    .t3-proto-header { display: flex; border-bottom: 1px solid black; align-items: center; padding: 5px;}
                    .t3-proto-header img { max-height: 40px; margin-right: 15px;}
                    .t3-proto-title { flex-grow: 1; text-align: center; font-weight: bold; font-size: 15pt;}
                    
                </style>
            </head>
            <body>
                <button class="print-btn" onclick="window.print()">🖨️ Imprimir Tudo</button>

                <!-- PÁGINA 1: FOLHA DE DESPACHO -->
                <div class="page">
                    <header>
                        <img class="brasao" src="$logo_src"><br>
                        <strong>Governo do Estado do Maranhão</strong><br>
                        <strong>PREFEITURA MUNICIPAL DE ROSÁRIO</strong><br>
                        <span style="font-size:8pt">Rua Urbano Santos, 970 &ndash; Centro &ndash; CNPJ n.º 41.479.569/0001-69</span><br>
                        <span style="font-size:8pt">CEP: 65.150-000 &ndash; Rosário - MA</span><br><br>
                        <div class="t1-title">FOLHA DE DESPACHO</div>
                    </header>

                    <table class="t1-table">
                        <tr>
                            <td class="t1-col-left" style="padding: 10px;">Ao gabinete para as devidas providencias</td>
                            <td class="t1-col-right text-center" style="padding: 20px;">
                                DATA:<br><br> $d / $m / $y.
                            </td>
                        </tr>
                        <tr>
                            <td class="t1-col-left" rowspan="4" style="padding: 0;">
                                <div class="t1-lines"></div><div class="t1-lines"></div><div class="t1-lines"></div>
                                <div class="t1-lines"></div><div class="t1-lines"></div><div class="t1-lines"></div>
                                <div class="t1-lines"></div><div class="t1-lines"></div><div class="t1-lines"></div>
                                <div class="t1-lines"></div><div class="t1-lines"></div><div class="t1-lines" style="border:none;"></div>
                            </td>
                            <td class="t1-col-right" style="height: 100px;"></td>
                        </tr>
                        <tr><td class="t1-col-right" style="height: 100px;"></td></tr>
                        <tr><td class="t1-col-right" style="height: 100px;"></td></tr>
                        <tr><td class="t1-col-right" style="height: 100px;"></td></tr>
                    </table>
                </div>

                <!-- PÁGINA 2: CAPA DE PROCESSO -->
                <div class="page text-center">
                    <img style="max-height: 100px; margin-top:20px;" src="$logo_src"><br>
                    <div class="t2-header">ESTADO DO MARANHÃO<br>PREFEITURA MUNICIPAL DE ROSÁRIO</div>

                    <div class="t2-sec" style="text-align: left;">
                        SECRETARIA MUNICIPAL DE: <span style="text-decoration: underline; font-weight:bold;">$secretaria</span>
                    </div>
                    
                    <div class="t2-box" style="text-align: left;">
                        <div class="t2-grid" style="margin-top: 5px;">
                            <div class="t2-cell">DATA:<br><br>$d / $m / $y.</div>
                            <div class="t2-cell">SETOR DE PROTOCOLO</div>
                            <div class="t2-cell">N.º DO PROCESSO<br><br><strong>$processo</strong></div>
                            <div class="t2-cell">SECRETARIA DE ORIGEM</div>
                            
                            <div class="t2-cell full" style="min-height: 100px;">
                                REQUERENTE: <br><strong style="font-size:12pt; display:inline-block; margin-top: 10px; margin-bottom: 20px;">$servidor</strong><br>
                                CONTATO: (  ) $telefone
                            </div>
                            
                            <div class="t2-cell full" style="min-height: 80px;">
                                ENDEREÇO: <br><strong>$logradouro, $complemento, $bairro, $cidade</strong>
                            </div>
                            
                            <div class="t2-cell full" style="min-height: 300px;">
                                ASSUNTO: <br><strong style="margin-top: 10px; display:inline-block;">$assunto</strong><br><br>
                                $infos
                            </div>
                        </div>
                    </div>
                </div>

                <!-- PÁGINA 3: FORMULÁRIO E PROTOCOLO -->
                <div class="page">
                    <div class="t3-header">
                        <img src="$logo_src">
                        <div class="t3-header-text">
                            PREFEITURA MUNICIPAL DE ROSÁRIO<br>
                            <span style="font-weight: normal; font-size: 8pt;">Rua Urbano Santos, 970 - Centro<br>Rosário - Maranhão</span><br><br>
                            Formulário de Requerimento do Processo de N.º <strong>$processo</strong><br>
                            Data de abertura: <strong>&nbsp;&nbsp;$d / $m / $y</strong>
                        </div>
                    </div>

                    <div class="t3-title">DADOS DO REQUERENTE</div>
                    <div class="t3-bodybox">
                        <div class="t3-grid">
                            <div class="t3-cell"><span class="t3-label">Requerente:</span>$servidor</div>
                            <div class="t3-cell"><span class="t3-label">CPF / CNPJ:</span>$cpf</div>
                        </div>
                        <div class="t3-grid">
                            <div class="t3-cell"><span class="t3-label">Logradouro:</span>$logradouro</div>
                            <div class="t3-cell"><span class="t3-label">Bairro:</span>$bairro</div>
                        </div>
                        <div class="t3-grid3">
                            <div class="t3-cell"><span class="t3-label">Complemento:</span>$complemento</div>
                            <div class="t3-cell"><span class="t3-label">Cidade:</span>$cidade</div>
                            <div class="t3-cell"><span class="t3-label">Telefone:</span>$telefone</div>
                        </div>
                        <div class="t3-cell" style="border: none; border-bottom: 1px solid black; min-height: 50px;">
                            <span class="t3-label">Informações Complementares:</span>$infos
                        </div>
                        <div class="t3-cell" style="border: none; min-height: 80px; padding: 10px;">
                            <span style="font-weight: bold; font-size: 9pt;">O requerente acima identificado vem respeitosamente requerer de V. Sa. que se digne conceder:</span>
                            <p style="margin-top: 10px; font-size: 11pt;">$assunto</p>
                        </div>
                    </div>

                    <div class="t3-footer">
                        Nestes termos, pede deferimento.<br><br>
                        Rosário-MA, $d de $m_texto de $y.<br>
                        <div class="t3-assinatura"></div>
                        Assinatura
                    </div>

                    <div class="t3-dashed"></div>

                    <div class="t3-proto-box">
                        <div class="t3-proto-header">
                            <img src="$logo_src">
                            <div class="t3-proto-title">PROTOCOLO</div>
                        </div>
                        <div class="t3-grid3" style="border-bottom: 1px solid black;">
                            <div class="t3-cell" style="border:none; border-right:1px solid black;"><span class="t3-label">Órgão:</span>$secretaria</div>
                            <div class="t3-cell" style="border:none; border-right:1px solid black;"><span class="t3-label">Processo:</span>$processo</div>
                            <div class="t3-cell" style="border:none;"><span class="t3-label">Data abertura:</span>$d / $m / $y</div>
                        </div>
                        <div>
                            <div class="t3-cell" style="border: none; border-bottom: 1px solid black;"><span class="t3-label">Requerente:</span>$servidor</div>
                            <div class="t3-cell" style="border: none; border-bottom: 1px solid black;"><span class="t3-label">Assunto:</span>$assunto</div>
                            <div class="t3-cell" style="border: none; min-height: 80px;"><span class="t3-label">Inf. Complementares:</span>$infos</div>
                        </div>
                        <div class="t3-footer" style="margin-top: 10px; margin-bottom: 10px;">
                            <div class="t3-assinatura" style="width: 50%; margin-top: 10px;"></div>
                            Assinatura Servidor
                        </div>
                    </div>

                </div>

            </body>
            </html>
            """)

            html_final = html_tpl.safe_substitute(
                processo=processo, servidor=servidor, assunto=assunto, secretaria=secretaria,
                cpf=cpf, telefone=telefone, logradouro=logradouro, bairro=bairro,
                cidade=cidade, complemento=complemento, infos=infos,
                d=d, m=m, y=y, m_texto=m_texto, logo_src=logo_src
            )

            with col_preview:
                st.success(f"✔️ Protocolo gerado com sucesso no banco local{gsalvo_msg}")
                components.html(html_final, height=520, scrolling=True)

    if not submitted:
        with col_preview:
            st.markdown("""
            <div style="height: 480px; display: flex; align-items: center; justify-content: center; border: 2px dashed rgba(255,255,255,0.2); border-radius: 12px; margin-top: 10px;">
                <p style="color: rgba(255,255,255,0.5) !important;">Preencha o formulário e clique em Gerar para visualizar os documentos nesta lateral.</p>
            </div>
            """, unsafe_allow_html=True)

    # Footer discreto ao final da página
    st.markdown("<div style='text-align: center; color: #6b7280; font-size: 11px; margin-top: 50px; font-family: monospace;'>desenvolvido por André Almeida Costa</div>", unsafe_allow_html=True)

if __name__ == "__main__":
    main()
