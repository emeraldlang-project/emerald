// ========================================
//        EMERALD - PROGRAMMA DI TEST
// ========================================

// 1. VARIABILI

str nome "DomeniGeco"
num eta 8
num versione 0.2

// 2. COSTANTI

*str linguaggio "Emerald"
*num anno 2026

// 3. LISTE

list linguaggi "Python" "C" "Emerald"

// 4. DIZIONARI

dict sviluppatore "nome":"DomeniGeco", "linguaggio":"Emerald"


// 5. OPERAZIONI MATEMATICHE

num a 10
num b 5

num somma a + b
num sottrazione a - b
num moltiplicazione a * b
num divisione a / b
num potenza a ** b

// 6. PRECISIONE DECIMALE

num preciso 0.1 + 0.2

// Modalità float forzata
num impreciso *0.1 + 0.2


// 7. FUNZIONI

make saluta, nome:
    print "Ciao" nome

make somma, a, b:
    return a + b

make presentazione, nome, eta:
    print "Mi chiamo" nome
    print "Ho" eta "anni"


// 8. CONDIZIONI

if eta >= 18:
    print "Sei maggiorenne!"

else if eta >= 14:
    print "Sei un adolescente!"

else:
    print "Sei minorenne!"


// 9. OPERATORI LOGICI

if eta > 0 and eta < 100:
    print "Eta valida!"

if eta == 8 or eta == 10:
    print "Eta riconosciuta!"

if not eta == 0:
    print "Eta diversa da zero!"


// 10. MODIFICA DELLE VARIABILI

eta 9

// 11. CHIAMATE DELLE FUNZIONI

saluta nome

presentazione nome eta

somma 10 20


// 12. COMMENTO MULTILINEA

/*
Questo è un commento multilinea.
Emerald può contenere descrizioni
su più righe.
*/


// 13. STAMPA DEI RISULTATI

print "========================"
print "      TEST EMERALD"
print "========================"

print "Linguaggio:" linguaggio
print "Sviluppatore:" nome
print "Versione:" versione

print "Somma:" somma
print "Precisione Decimal:" preciso
print "Modalita Float:" impreciso

print "Test completato!"
