import streamlit as st
import unicodedata

# --- CONFIGURARE GENERALĂ ---
st.set_page_config(page_title="Presto - Panou Central", page_icon="🍕", layout="wide")
st.title("🍕 Panou Central - Presto")


def normalize(text):
    """Litera mica + fara diacritice, pentru cautare iertatoare."""
    text = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in text if not unicodedata.combining(c))


# --- DATE INITIALE ADMIN ---
PRODUSE_INITIALE = [
    ("Baclava", 1.0), ("Tiramisu", 1.0), ("Cheesecake", 1.0), ("Kataif", 1.0),
    ("Placinta cu iaurt/cu mere", 1.0), ("Salam de biscuiti", 1.0), ("Gogosi", 1.0),
    ("Bucket gogosi", 1.0), ("Inghetata", 1.0), ("Limonada", 1.0), ("Hamburger pui", 0.5),
    ("Painica mare", 0.2), ("Paste Quattro Formaggi", 0.5), ("Pizza Napoletta", 1.0),
    ("Painica napolettana", 1.0), ("Pita Gyros", 0.5), ("Bere Prost", 1.0),
    ("Shaorma cu pui crispy", 0.5), ("Salata de pui crispy", 0.5), ("Mozzarella", 0.3),
    ("Grana padano", 0.3), ("Pui ZAO", 1.0),
    ("Mix de fructe prajit/in caramel", 1.0), ("Pui sichuan", 1.0), ("Wings bucket", 2.0),
    ("Apa BAX", 2.0), ("Lapte prajit", 1.0), ("Vita tibetana", 1.0)
]

# --- INIȚIALIZARE SESSION STATE ---
if 'start' not in st.session_state:
    st.session_state['start'] = 0
if 'actual' not in st.session_state:
    st.session_state['actual'] = 0
if 'target' not in st.session_state:
    st.session_state['target'] = 0.0
if 'istoric_target' not in st.session_state:
    st.session_state['istoric_target'] = []

if 'produse_custom' not in st.session_state:
    st.session_state['produse_custom'] = {nume: val for nume, val in PRODUSE_INITIALE}


def adauga_la_target(nume, valoare):
    st.session_state['target'] += valoare
    st.session_state['istoric_target'].append((nume, valoare))
    st.session_state['ultimul_adaugat'] = f"Adăugat: {nume} (+{valoare:.2f} lei)"


# --- CREARE TABURI ---
tab_disp, tab_admin, tab_calc = st.tabs([
    "⚙️ Dispecerat (Comenzi)",
    "📦 Admin Produse (Target)",
    "🧮 Calculator Discounturi"
])

# ==========================================
# 1. TAB DISPECERAT (COMENZI & TARGET)
# ==========================================
with tab_disp:
    st.header("⚙️ Dispecerat Presto")

    c1, c2 = st.columns(2)
    st.session_state['start'] = c1.number_input(
        "Număr comandă la început de tură:", value=int(st.session_state['start']), step=1)
    st.session_state['actual'] = c2.number_input(
        "Număr comandă actual:", value=int(st.session_state['actual']), step=1)

    total_comenzi = st.session_state['actual'] - st.session_state['start']
    if total_comenzi < 0:
        st.warning("⚠️ Numărul actual e mai mic decât cel de la început de tură. Verifică valorile.")
    st.info(f"📦 Comenzi totale: {total_comenzi}")

    st.subheader("🎯 Adăugare Target")
    with st.form("search_form", clear_on_submit=True):
        query = st.text_input("Scrie produsul și apasă Enter:")
        submit = st.form_submit_button("Caută")

    if submit and query:
        q = normalize(query.strip())
        res = [(n, v) for n, v in st.session_state['produse_custom'].items()
               if q in normalize(n)]

        if len(res) == 1:
            adauga_la_target(res[0][0], res[0][1])
            st.session_state.pop('res_list', None)
            st.rerun()
        elif len(res) > 1:
            st.session_state['res_list'] = res
        else:
            st.session_state.pop('res_list', None)
            st.error("Produs negăsit.")

    if 'res_list' in st.session_state:
        res = st.session_state['res_list']
        optiuni = {f"{p[0]} ({p[1]:.2f} lei)": p for p in res}
        sel = st.selectbox("Alege produsul:", options=list(optiuni.keys()))
        if st.button("Confirmă Adăugarea"):
            p_ales = optiuni[sel]
            adauga_la_target(p_ales[0], p_ales[1])
            del st.session_state['res_list']
            st.rerun()

    if st.session_state.get('ultimul_adaugat'):
        st.success(st.session_state['ultimul_adaugat'])

    st.metric("🎯 Target Acumulat", f"{st.session_state['target']:.2f} lei")

    col_undo, col_reset = st.columns(2)
    if col_undo.button("↩️ Anulează ultima adăugare",
                       disabled=not st.session_state['istoric_target']):
        nume, valoare = st.session_state['istoric_target'].pop()
        st.session_state['target'] -= valoare
        st.session_state['ultimul_adaugat'] = f"Anulat: {nume} (-{valoare:.2f} lei)"
        st.rerun()

    if not st.session_state.get('confirm_reset'):
        if col_reset.button("Reset Target",
                            disabled=st.session_state['target'] == 0):
            st.session_state['confirm_reset'] = True
            st.rerun()
    else:
        col_reset.warning("Sigur resetezi tot targetul?")
        if col_reset.button("Da, resetează"):
            st.session_state['target'] = 0.0
            st.session_state['istoric_target'] = []
            st.session_state.pop('ultimul_adaugat', None)
            st.session_state['confirm_reset'] = False
            st.rerun()
        if col_reset.button("Nu, păstrează"):
            st.session_state['confirm_reset'] = False
            st.rerun()

    if st.session_state['istoric_target']:
        with st.expander(f"🧾 Istoric adăugări ({len(st.session_state['istoric_target'])})"):
            for nume, valoare in reversed(st.session_state['istoric_target']):
                st.write(f"{nume}: +{valoare:.2f} lei")

# ==========================================
# 2. TAB ADMIN PRODUSE
# ==========================================
with tab_admin:
    st.header("📦 Admin Produse")

    st.subheader("➕ Adaugă Produs Nou")
    with st.form("new_prod", clear_on_submit=True):
        n_nume = st.text_input("Nume Produs")
        n_val = st.number_input("Valoare (lei)", step=0.1, min_value=0.0, value=1.0)
        if st.form_submit_button("Salvează"):
            if not n_nume.strip():
                st.error("Eroare: Scrie numele produsului!")
            elif n_val <= 0:
                st.error("Eroare: Valoarea trebuie să fie mai mare decât 0!")
            elif normalize(n_nume.strip()) in [normalize(n) for n in st.session_state['produse_custom']]:
                st.error("Eroare: Produsul există deja!")
            else:
                st.session_state['produse_custom'][n_nume.strip()] = n_val
                st.success("Produs adăugat!")
                st.rerun()

    st.divider()
    st.subheader("📋 Produse Existente")

    filtru = st.text_input("🔎 Filtrează produsele:", key="filtru_admin")
    produse_sortate = sorted(st.session_state['produse_custom'].items())
    if filtru.strip():
        f = normalize(filtru.strip())
        produse_sortate = [(n, v) for n, v in produse_sortate if f in normalize(n)]

    if not produse_sortate:
        st.info("Niciun produs găsit pentru filtrul ales.")

    for nume, valoare in produse_sortate:
        col_n, col_v, col_d = st.columns([0.5, 0.3, 0.2])
        col_n.write(nume)
        valoare_noua = col_v.number_input(
            "Valoare (lei)", value=float(valoare), step=0.1, min_value=0.0,
            key=f"val_prod_{nume}", label_visibility="collapsed")
        if valoare_noua != valoare:
            st.session_state['produse_custom'][nume] = valoare_noua
            st.rerun()
        if st.session_state.get('confirm_delete') == nume:
            if col_d.button("Confirmă ștergerea", key=f"confirm_del_{nume}"):
                del st.session_state['produse_custom'][nume]
                st.session_state.pop('confirm_delete', None)
                st.rerun()
            if col_d.button("Anulează", key=f"cancel_del_{nume}"):
                st.session_state.pop('confirm_delete', None)
                st.rerun()
        elif col_d.button("Șterge", key=f"del_prod_{nume}"):
            st.session_state['confirm_delete'] = nume
            st.rerun()

# ==========================================
# 3. TAB CALCULATOR DISCOUNTURI
# ==========================================
with tab_calc:
    st.header("🧮 Calculator Discounturi")

    col_c1, col_c2 = st.columns(2)

    with col_c1:
        pret_initial = st.number_input("Preț inițial (lei):", min_value=0.0, value=100.0, step=1.0)
        discount_procent = st.number_input("Discount (%):", min_value=0.0, max_value=100.0, value=10.0, step=1.0)

    # Calcul corect
    valoare_discount = (pret_initial * discount_procent) / 100
    pret_final = pret_initial - valoare_discount

    with col_c2:
        st.markdown("### Rezultat:")
        st.metric("Valoare Discount", f"- {valoare_discount:.2f} lei")
        st.metric("Preț Final după Discount", f"{pret_final:.2f} lei")
