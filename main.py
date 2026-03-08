import streamlit as st
import sqlite3
import pandas as pd
def init_db():
    conn = sqlite3.connect('estoque.db')
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS produtos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            quantidade INTEGER NOT NULL,
            preco REAL NOT NULL
        )
    ''')
    conn.commit()
    return conn
conn = init_db()
st.set_page_config(page_title="Gestão de Estoque", page_icon="📦")
st.title("📦 Sistema de Gestão de Estoque")
tab_consultar, tab_cadastrar, tab_atualizar, tab_excluir = st.tabs([
    "Consultar (R)", "Cadastrar (C)", "Atualizar (U)", "Excluir (D)"
])
with tab_consultar:
    st.header("Consultar Produtos")
    df = pd.read_sql_query("SELECT * FROM produtos", conn)
    if not df.empty:
        df_display = df.copy()
        df_display['preco'] = df_display['preco'].apply(lambda x: f"R$ {x:.2f}")
        st.dataframe(df_display, use_container_width=True, hide_index=True)
    else:
        st.info("O estoque está vazio no momento. Vá para a aba 'Cadastrar' para adicionar itens.")
with tab_cadastrar:
    st.header("Cadastrar Novo Produto")
    with st.form("form_cadastrar", clear_on_submit=True):
        nome = st.text_input("Nome do Produto*")
        quantidade = st.number_input("Quantidade em Estoque", min_value=0, step=1)
        preco = st.number_input("Preço Unitário (R$)", min_value=0.0, step=0.01)
        submit_cadastrar = st.form_submit_button("Cadastrar Produto")
        if submit_cadastrar:
            if nome.strip() == "":
                st.error("O nome do produto é obrigatório!")
            else:
                cursor = conn.cursor()
                cursor.execute("INSERT INTO produtos (nome, quantidade, preco) VALUES (?, ?, ?)", 
            (nome, quantidade, preco))
                conn.commit()
                st.success(f"Produto '{nome}' cadastrado com sucesso!")
                st.rerun()
with tab_atualizar:
    st.header("Atualizar Estoque ou Preço")
    df_atualizar = pd.read_sql_query("SELECT id, nome FROM produtos", conn)
    if not df_atualizar.empty:
        opcoes_produtos = dict(zip(df_atualizar['id'], df_atualizar['nome']))
        produto_selecionado = st.selectbox(
            "Selecione o Produto para Atualizar", 
            options=opcoes_produtos.keys(), 
            format_func=lambda x: f"ID: {x} - {opcoes_produtos[x]}"
        )
        cursor = conn.cursor()
        cursor.execute("SELECT quantidade, preco FROM produtos WHERE id=?", (produto_selecionado,))
        qtd_atual, preco_atual = cursor.fetchone()
        with st.form("form_atualizar"):
            nova_qtd = st.number_input("Nova Quantidade", min_value=0, value=qtd_atual, step=1)
            novo_preco = st.number_input("Novo Preço (R$)", min_value=0.0, value=preco_atual, step=0.01)
            submit_atualizar = st.form_submit_button("Salvar Alterações")
            if submit_atualizar:
                cursor.execute("UPDATE produtos SET quantidade=?, preco=? WHERE id=?", 
            (nova_qtd, novo_preco, produto_selecionado))
                conn.commit()
                st.success("Dados do produto atualizados com sucesso!")
                st.rerun()
    else:
        st.info("Nenhum produto disponível para atualizar.")
with tab_excluir:
    st.header("Excluir Produto")
    df_excluir = pd.read_sql_query("SELECT id, nome FROM produtos", conn)
    if not df_excluir.empty:
        opcoes_produtos_excluir = dict(zip(df_excluir['id'], df_excluir['nome']))
        id_para_excluir = st.selectbox(
            "Selecione o Produto para Excluir", 
            options=opcoes_produtos_excluir.keys(), 
            format_func=lambda x: f"ID: {x} - {opcoes_produtos_excluir[x]}",
            key="selectbox_excluir"
        )
        st.warning("⚠️ Atenção: Esta ação não pode ser desfeita.")
        if st.button("Confirmar Exclusão", type="primary"):
            cursor = conn.cursor()
            cursor.execute("DELETE FROM produtos WHERE id=?", (id_para_excluir,))
            conn.commit()
            st.success("Produto excluído permanentemente.")
            st.rerun()
    else:
        st.info("Nenhum produto disponível para excluir.")