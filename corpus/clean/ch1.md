# Chapitre 1 : Introduction aux probabilités

## [ch1-s1] Cours de Probabilités

**Chapitre 1 : Introduction aux probabilités**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch1-s2] Objectifs du chapitre

À la fin de ce chapitre, l'étudiant doit savoir :

- manipuler les ensembles et leurs opérations ;
- appliquer les principes additif et multiplicatif ;
- distinguer arrangements, permutations et combinaisons ;
- dénombrer des configurations soumises à des contraintes ;
- calculer une probabilité dans un univers fini équiprobable.

## [ch1-s3] Plan du cours

1. Rappels de théorie des ensembles
2. Analyse Combinatoire
   - Arrangement
   - Permutations
   - Combinaisons

## [ch1-s4] Pourquoi apprendre à dénombrer ?

Dénombrer consiste à compter les éléments d'un ensemble fini.

**Quelques problèmes**

- Combien de codes de six chiffres peut-on former ?
- Combien de groupes de quatre étudiants parmi trente ?
- Combien de classements pour huit participants ?
- Quelle est la probabilité d'obtenir une composition donnée ?

**Démarche**

Décrire précisément un résultat, identifier les contraintes, puis choisir une méthode de comptage.

## [ch1-s5] Ensemble et appartenance

**Définition**

Un ensemble est une collection d'éléments distincts. L'écriture $x \in A$ signifie que $x$ appartient à $A$.

Pour $A = \{1, 3, 5, 7\}$ : $3 \in A$ et $4 \notin A$.

**Ensemble et liste ordonnée**

Dans un ensemble, l'ordre et les répétitions ne changent rien :
$$\{1, 2, 3\} = \{3, 1, 2\} = \{1, 1, 2, 3\}.$$
En revanche, $(1, 2, 3) \neq (3, 1, 2)$.

## [ch1-s6] Description d'un ensemble

**En extension**

On énumère les éléments : $A = \{2, 4, 6, 8, 10\}$.

**En compréhension**

On caractérise les éléments par une propriété :
$$A = \{2k \mid k \in \{1, 2, 3, 4, 5\}\}.$$

Les deux écritures décrivent le même ensemble.

## [ch1-s7] Description d'un ensemble

**Remarque :**

- Un ensemble peut être défini en donnant la liste exhaustive de ses éléments. On parle alors de définition en extension.
- On peut aussi définir un ensemble en indiquant une propriété que vérifient tous les éléments de l'ensemble, et aucun autre. Une telle propriété est dite propriété caractéristique, et elle permet une définition en compréhension de l'ensemble.

## [ch1-s8] Inclusion (sous ensemble)

**Définition : Sous-ensemble**

On dit qu'un ensemble $E$ est inclus dans un ensemble $F$ si tout élément de $E$ est un élément de $F$. Dans ce cas, on dit que $E$ est un sous-ensemble de $F$.

**Inclusion**

$$A \subseteq B \iff \forall x,\ x \in A \implies x \in B.$$

Exemple : $\{1, 3\} \subseteq \{1, 2, 3, 4\}$.

## [ch1-s9] Egalité

**Définition : Egalité**

Deux ensembles $E$ et $F$ sont égaux si tout élément de l'un est élément de l'autre, autrement dit si $a \in E$ alors $a \in F$ et si $b \in F$ alors $b \in E$.

**Égalité**

$$A = B \iff A \subseteq B \text{ et } B \subseteq A.$$

Pour tout ensemble $A$ : $\emptyset \subseteq A$ et $A \subseteq A$.

## [ch1-s10] Union et intersection

$$A \cup B = \{x \mid x \in A \text{ ou } x \in B\}, \qquad A \cap B = \{x \mid x \in A \text{ et } x \in B\}.$$

**Exemple**

Si $A = \{1, 2, 3, 4\}$ et $B = \{3, 4, 5, 6\}$, alors : $A \cup B = \{1, 2, 3, 4, 5, 6\}$, $A \cap B = \{3, 4\}$.

Le « ou » est inclusif : un élément de l'union peut appartenir aux deux ensembles.

## [ch1-s11] Différence et complémentaire

$$A \setminus B = \{x \mid x \in A \text{ et } x \notin B\}.$$

Pour $A = \{1, 2, 3, 4\}$ et $B = \{3, 4, 5, 6\}$ : $A \setminus B = \{1, 2\}$, $B \setminus A = \{5, 6\}$.

**Complémentaire dans un univers $\Omega$**

$$A^c = \Omega \setminus A.$$

Si $\Omega = \{1, \dots, 8\}$, alors $A^c = \{5, 6, 7, 8\}$.

Le complémentaire dépend de l'univers choisi.

## [ch1-s12] Ensembles disjoints et partition

Deux ensembles sont disjoints lorsque $A \cap B = \emptyset$.

**Partition de $\Omega$**

Les ensembles $A_1, \dots, A_k$ forment une partition si :

1. chaque partie est non vide ;
2. les parties sont deux à deux disjointes ;
3. $A_1 \cup \dots \cup A_k = \Omega$.

Chaque élément appartient alors à exactement une partie, et
$$\operatorname{card} \Omega = \sum_{i=1}^{k} \operatorname{card} A_i.$$

## [ch1-s13] Propriétés des opérations

**Commutativité**

$$A \cup B = B \cup A, \qquad A \cap B = B \cap A.$$

**Distributivité**

$$A \cap (B \cup C) = (A \cap B) \cup (A \cap C), \qquad A \cup (B \cap C) = (A \cup B) \cap (A \cup C).$$

**Complémentaire**

$$A \cup A^c = \Omega, \qquad A \cap A^c = \emptyset.$$

## [ch1-s14] Lois de De Morgan

**Deux identités**

$$(A \cup B)^c = A^c \cap B^c, \qquad (A \cap B)^c = A^c \cup B^c.$$

**Interprétation**

Si $A$ désigne les pratiquants de tennis et $B$ ceux de natation :

- $(A \cup B)^c$ : ne pratiquer ni l'un ni l'autre ;
- $(A \cap B)^c$ : ne pas pratiquer les deux simultanément.

Pour la première identité, on exclut à la fois $A$ et $B$.

## [ch1-s15] Cardinal d'une union

$$\operatorname{card}(A \cup B) = \operatorname{card} A + \operatorname{card} B - \operatorname{card}(A \cap B)$$

Dans $\operatorname{card} A + \operatorname{card} B$, les éléments communs sont comptés deux fois.

**Exemple**

20 étudiants pratiquent le tennis, 15 la natation et 8 les deux. Le nombre de pratiquants d'au moins un sport est :
$$20 + 15 - 8 = 27.$$

Si les ensembles sont disjoints, on retrouve $\operatorname{card}(A \cup B) = \operatorname{card} A + \operatorname{card} B$.

## [ch1-s16] Inclusion-exclusion pour trois ensembles

$$\operatorname{card}(A \cup B \cup C) = \operatorname{card} A + \operatorname{card} B + \operatorname{card} C - \operatorname{card}(A \cap B) - \operatorname{card}(A \cap C) - \operatorname{card}(B \cap C) + \operatorname{card}(A \cap B \cap C).$$

**Justification**

Un élément des trois ensembles est compté trois fois, puis soustrait trois fois. Il faut donc le rajouter une fois.

## [ch1-s17] Produit cartésien

$$A \times B = \{(a, b) \mid a \in A,\ b \in B\}.$$

Pour $A = \{a, b\}$ et $B = \{1, 2, 3\}$ :
$$A \times B = \{(a, 1), (a, 2), (a, 3), (b, 1), (b, 2), (b, 3)\}.$$

**Cardinal**

$$\operatorname{card}(A \times B) = \operatorname{card} A \cdot \operatorname{card} B$$

Plus généralement, $\operatorname{card}(A_1 \times \dots \times A_p) = \prod_{i=1}^{p} \operatorname{card} A_i$.

## [ch1-s18] Ensemble des parties

L'ensemble de tous les sous-ensembles de $A$ se note $\mathcal{P}(A)$. Pour $A = \{a, b, c\}$ :
$$\mathcal{P}(A) = \{\emptyset, \{a\}, \{b\}, \{c\}, \{a, b\}, \{a, c\}, \{b, c\}, \{a, b, c\}\}.$$

**Résultat et justification**

Si $\operatorname{card} A = n$, alors $\operatorname{card} \mathcal{P}(A) = 2^n$. Chaque élément possède deux possibilités : être retenu ou non.

## [ch1-s19] Exercice 1 : opérations sur les ensembles

On considère $\Omega = \{1, 2, \dots, 15\}$ et :
$$A = \{x \in \Omega \mid x \text{ est pair}\}, \qquad B = \{x \in \Omega \mid x \text{ est multiple de } 3\}.$$

1. Écrire $A$ et $B$ en extension.
2. Déterminer $A \cap B$ et $A \cup B$.
3. Déterminer $A \setminus B$ et $A^c$.
4. Vérifier la formule du cardinal de l'union.

## [ch1-s20] Correction de l'exercice 1

- $A = \{2, 4, 6, 8, 10, 12, 14\}$,
- $B = \{3, 6, 9, 12, 15\}$,
- $A \cap B = \{6, 12\}$,
- $A \cup B = \{2, 3, 4, 6, 8, 9, 10, 12, 14, 15\}$,
- $A \setminus B = \{2, 4, 8, 10, 14\}$,
- $A^c = \{1, 3, 5, 7, 9, 11, 13, 15\}$.

Vérification : $\operatorname{card}(A \cup B) = 7 + 5 - 2 = 10$.

## [ch1-s21] Exercice 2 : enquête dans une classe

Dans une classe de 40 étudiants :

- 24 connaissent Python ;
- 18 connaissent Java ;
- 10 connaissent les deux langages.

Déterminer le nombre d'étudiants qui connaissent :

1. au moins un langage ;
2. uniquement Python ;
3. exactement un langage ;
4. aucun des deux langages.

## [ch1-s22] Correction de l'exercice 2

Notons $P$ et $J$ les ensembles correspondants.

1. Au moins un langage : $\operatorname{card}(P \cup J) = 24 + 18 - 10 = 32$.
2. Uniquement Python : $24 - 10 = 14$.
3. Exactement un langage : $(24 - 10) + (18 - 10) = 22$.
4. Aucun langage : $40 - 32 = 8$.

## [ch1-s23] Analyse Combinatoire

(Page de section.)

## [ch1-s24] Introduction

L'analyse combinatoire est une branche des mathématiques qui étudie comment dénombrer des objets ou compter le nombre d'éléments d'un ensemble fini de grande cardinal.

- comment classer 2 élèves ? 3 ? 4 ? ... 20 ?
- combien de façons peut-on colorier une carte avec $k$ couleurs, de telle sorte que deux pays frontaliers soient de couleur différente ?
- comment développer $(x + y)^8$ rapidement (Triangle de Pascal) ?

Comprendre comment compter devient rapidement important.

## [ch1-s25] Analyse combinatoire - Principe de multiplication

Permet de compter le nombre de résultats d'expériences qui peuvent se décomposer en une succession de sous-expériences.

**Définition :**

Si une action peut être obtenue par de $n_1$ façon différentes, puis suivant cette action, de $n_2$ façon différentes indépendantes des précédentes et ainsi de suite jusqu'à la dernière façon, alors le nombre de possibilités correspondant à l'ensemble de ces actions est $N = \prod_{i=1}^{n} n_i$. On appelle factorielle et on le note
$$n! = \prod_{i=1}^{n} i$$
par convention on a $0! = 1$.

## [ch1-s26] Analyse combinatoire - Principe de multiplication

**Remarque :**

Dès que $n$ dépasse la dizaine, $n!$ se compte en millier ; il est bon des fois d'utiliser la formule d'approximation dites de Sterling :
$$n! = \left(\frac{n}{e}\right)^n \sqrt{2\pi n}$$

## [ch1-s27] Analyse combinatoire - Principe de multiplication

**Exemple**

1. On veut garer 3 voitures sur un parking de 6 places. Combien y a-t-il de possibilités de garer les voitures ?
2. Combien y a-t-il de nombre de façon de placer 5 étudiants dans 5 places différentes ?

Réponse 1 : Toutes les voitures sont différentes. Il y a 6 places de parking.

- La première voiture aura donc 6 possibilités pour se garer.
- Une fois la 1ère voiture garée, il ne restera que 5 possibilités pour la 2.
- La 3ème voiture qui arrive n'aura que 4 possibilités.

## [ch1-s28] Analyse combinatoire - Principe de multiplication

1. Les 3 voitures qui se garent représentent 3 épreuves successives, ayant respectivement 6, 5, 4 possibilités chacune. Donc au total, on aura : $6 \times 5 \times 4 = 120$ façons de choisir l'emplacement de 3 voitures lorsqu'on a 6 places de parking.
2. Le nombre de façon de placer 5 étudiants dans 5 places différentes est $5! = 5 \times 4 \times 3 \times 2 \times 1 = 120$.

## [ch1-s29] Analyse combinatoire - Définitions

**Définitions :**

- Disposition sans répétition : c'est une disposition où un élément peut apparaître 0 ou 1 fois.
- Disposition avec répétition : un élément peut figurer plus d'une fois.
- Disposition ordonnée : l'ordre d'obtention d'un élément est important. Ex. les éléments constituant la plaque minéralogique d'un véhicule.
- Disposition non-ordonnée : l'ordre d'obtention d'un élément n'est pas important, on n'en tient pas compte dans la caractérisation de la disposition. Ex. les numéros issus d'un tirage du loto.

## [ch1-s30] Analyse combinatoire : Arrangement

**Définition : Arrangement**

Etant donné un ensemble $E$ de $n$ éléments, on appelle arrangement de $p$ éléments toute suite ordonnée de $p$ éléments pris parmi les $n$ éléments. Le nombre d'arrangements de $p$ éléments pris parmi $n$ éléments est noté $\mathcal{A}_n^p$.

**Remarque :**

On a nécessairement $1 \le p \le n$, $p \in \mathbb{N}^*$. Si $n < p$ alors $\mathcal{A}_n^p = 0$.

Deux type d'arrangement :

## [ch1-s31] Analyse combinatoire : Arrangement

**Définition : Arrangements sans répétition**

Lorsque chaque objet ne peut être observé qu'une seule fois dans un arrangement, le nombre d'arrangements sans répétition (tirage sans remise) de $p$ éléments parmi $n$ est alors
$$\mathcal{A}_n^p = \frac{n!}{(n-p)!} \quad \text{avec} \quad 1 \le p \le n.$$

- Réaliser un arrangement sans répétition des éléments d'ensemble $E$, c'est déterminer un $p$-uplet $(x_1, \dots, x_p)$ d'éléments deux à deux distincts.
- C'est aussi définir une application injective d'un ensemble $F$ à $p$ éléments dans $E$ à $n$ éléments.

## [ch1-s32] Analyse combinatoire : Arrangement

**Explication :**

- Pour le premier élément tiré, il y a $n$ manières de ranger l'élément parmi $n$.
- Pour le second élément tiré, il n'existe que $n-1$ manières de ranger l'élément, car le premier élément ne peut plus être pris en compte.
- Ainsi pour les $p$ éléments tirés parmi $n$, si $1 \le p \le n$ il aura :

$$\mathcal{A}_n^p = n(n-1)(n-2)\cdots(n-p+1) = n(n-1)(n-2)\cdots(n-p+1)\frac{(n-p)(n-p-1)\cdots 2 \times 1}{(n-p)(n-p-1)\cdots 2 \times 1} = \frac{n!}{(n-p)!}$$

## [ch1-s33] Analyse combinatoire : Arrangement

**Exemple 1 :**

Si on considère une urne qui contient 9 boules (3 rouges, 3 noires et 3 blanches). On tire 4 boules sans remise de cette urne. Combien de nombres de tirage possible ?

Il s'agit d'un arrangement sans répétition, le nombre de tirage possible est de
$$\mathcal{A}_9^4 = 9 \times 8 \times 7 \times 6 \times 5 = 15120$$

## [ch1-s34] Analyse combinatoire : Arrangement

**Exemple 2 :**

Combien de mots de 10 lettres peut-on former avec les 26 lettres de l'alphabet si on utilise chaque lettre une seule fois ?

On peut le voir comme étant le nombre possible d'arrangements que l'on peut faire avec un échantillon de 10 éléments parmi 26 :
$$\mathcal{A}_{26}^{10} = 190275022309680000$$

## [ch1-s35] Analyse combinatoire : Arrangement

**Exemple 3 :**

Un cadenas à numéros a trois roues ; chacune porte les numéros 0 à 9. Chaque secret est composé de trois numéros différents. Combien de "nombres" secrets y a-t-il ?

Il s'agit d'un arrangement sans répétition, le nombre de secrets possible est de $\mathcal{A}_{10}^3$.

## [ch1-s36] Analyse combinatoire : Arrangement

**Définition : Arrangements avec répétition**

Lorsqu'un élément peut être observé plusieurs fois dans un arrangement, le nombre d'arrangements avec répétition (tirage avec remise) de $p$ éléments pris parmi $n$ est alors
$$\mathcal{A}_n^p = n^p.$$

Réaliser un arrangement avec répétition des éléments d'ensemble $E$, c'est aussi définir une application d'un ensemble $F$ à $p$ éléments dans $E$ à $n$ éléments.

## [ch1-s37] Analyse combinatoire : Arrangement

**Explication :**

- Pour le premier élément tiré, il y a $n$ manières de ranger l'élément parmi $n$.
- Pour le second élément tiré, il existe également $n$ possibilités d'arrangements car le premier élément fait de nouveau partie des $n$ éléments.
- En effet on a $n$ possibilités pour chaque place.

## [ch1-s38] Analyse combinatoire : Arrangement

**Exemple :**

Si on considère une urne qui contient 9 boules (3 rouges, 3 noires et 3 blanches). On tire 4 boules avec remise de cette urne. Combien de nombres de tirage possible ?

Il s'agit d'un arrangement avec répétition, le nombre de tirage possible est de $9^4$.

## [ch1-s39] Analyse combinatoire : Arrangement

**Exemple :**

Combien de mots de 10 lettres peut-on former avec les 26 lettres de l'alphabet si on peut réutiliser les lettres ?

A chaque position (1 à 10) on peut mettre 26 lettres différentes donc le nombre sera $26^{10}$.

## [ch1-s40] Analyse combinatoire : Arrangement

**Exemple :**

Un cadenas à numéros a trois roues ; chacune porte les numéros 0 à 9. Combien de "nombres" secrets y a-t-il ?

Il s'agit d'un arrangement avec répétition, le nombre de secrets possible est de $10^3$.

## [ch1-s41] Analyse combinatoire : Permutations

**Définition : Permutation**

Une permutation est un rangement ordonné de $n$ objets distinguables. C'est également une bijection d'un ensemble de $n$ éléments vers lui même.

Deux types de permutation

## [ch1-s42] Analyse combinatoire : Permutations

**Définition : Permutations sans répétition**

Etant donné un ensemble $E$ de $n$ éléments ; on appelle permutation de $n$ éléments distincts, toutes suites ordonnées de $n$ éléments. Le nombre de permutation de $n$ éléments est noté $P_n = n!$.

## [ch1-s43] Analyse combinatoire : Permutations

**Explication :**

La permutation sans répétition constitue un cas particulier d'arrangement lorsque $n = p$.
$$\mathcal{A}_n^n = \frac{n!}{(n-n)!} = n!.$$

- Réaliser une permutation sans répétition des éléments d'ensemble $E$, c'est réaliser un tirage exhaustif sans remise des éléments de $E$ en tenant compte de l'ordre du tirage.
- C'est aussi définir une bijection de l'ensemble $E$ sur lui-même.

## [ch1-s44] Analyse combinatoire : Permutations

**Exemple 1 :**

Combien de mots différents peut on écrire en permutant les lettres du mot "Yasine".

Le nombre de mots que l'on peut former est le nombre des $\{1, 1, 1, 1, 1, 1\}$-permutations (sans répétition) de l'ensemble des lettres "Yasine", soit $P = 6!$.

## [ch1-s45] Analyse combinatoire : Permutations

**Exemple 2 :**

Combien de nombres différents peut-on écrire avec les chiffres 3, 4, 5, 0 ?

Le nombre est $4!$.

## [ch1-s46] Analyse combinatoire : Permutations

**Exemple 3 :**

Combien de permutations possibles des lettres A, B et C ?

Les permutations possibles des lettres A, B et C sont : ABC, ACB, BAC, BCA, CAB, CBA, soit $3! = 6$ permutations.

## [ch1-s47] Analyse combinatoire : Permutations

**Définition : Permutations avec répétition**

Soit $E$ un ensemble tel que $\operatorname{Card}(E) = n$ et soit $n_1, n_2, \dots, n_r$ des entiers naturels tels que $\sum_{i=1}^{r} n_i = n$. On appelle permutations avec répétition de $E$ une disposition ordonnée de $n$ éléments. Parmi les $n$ éléments on trouve $n_1$ éléments de $a_1$, $n_2$ éléments de $a_2$, ..., $n_r$ éléments de $a_r$ :
$$\Big(\underbrace{(a_1, \dots, a_1)}_{n_1};\ \underbrace{(a_2, \dots, a_2)}_{n_2};\ \dots;\ \underbrace{(a_r, \dots, a_r)}_{n_r}\Big)$$

Le nombre de permutations est
$$P_{n_1, n_2, \dots, n_r} = \frac{n!}{n_1!\, n_2! \cdots n_r!}.$$

## [ch1-s48] Analyse combinatoire : Permutations

**Exemple 1 :**

Combien de mots différents peut on écrire en permutant les lettres du mot "Yassine".

Le nombre de mots que l'on peut former est le nombre des $\{1, 1, 2, 1, 1, 1\}$-permutations (avec répétition) de l'ensemble des lettres "Yassine", soit
$$P = \frac{7!}{1!\,1!\,2!\,1!\,1!\,1!} = \frac{7!}{2!} = 2520.$$

## [ch1-s49] Analyse combinatoire : Permutations

**Exemple 2 :**

Combien de nombres différents peut-on écrire avec les chiffres 3, 4, 5, 0, 3 ?

Le nombre est $P = \dfrac{5!}{2!}$.

## [ch1-s50] Analyse combinatoire : Permutations

**Exemple 3 :**

Combien de permutations possibles des lettres A, B, B, B et C ?

Elles sont : ABBBC, ABBCB, ABCBB, ACBBB, CABBB, BABBC, BABCB, BACBB, BCABB, CBABB, BBABC, BBACB, BBCAB, BCBAB, CBBAB, BBBAC, BBBCA, BBCBA, BCBBA, CBBBA.

Le nombre est $P = \dfrac{5!}{3!} = 20$ permutations.

## [ch1-s51] Analyse combinatoire : Permutations

**Exemple 4 :**

Combien de permutations possibles des lettres A, B, B, C et C ?

Le nombre est $P = \dfrac{5!}{2!\,2!} = 30$ permutations.

## [ch1-s52] Analyse combinatoire : Combinaisons

**Définition : Combinaisons**

Etant donné un ensemble de $n$ éléments ; on appelle combinaison de $p$ éléments, tout sous-ensemble de $p$ éléments non ordonné pris parmi les $n$ éléments.

## [ch1-s53] Analyse combinatoire : Combinaisons

**Définition : Combinaisons sans répétition**

On appelle combinaison sans répétition de $p$ éléments pris parmi $n$ et sans remise d'un ensemble $E$ toute disposition non ordonnée de $p$ éléments de $E$. Le nombre de combinaison est
$$C_n^p = \frac{\mathcal{A}_n^p}{p!} = \frac{n!}{p!\,(n-p)!}, \quad \text{avec } p \le n.$$

## [ch1-s54] Analyse combinatoire : Combinaisons

**Explication :**

Pour une disposition ordonnée de $p$ éléments parmi $n$ sans répétition.

- Il y a $\mathcal{A}_n^p$ possibilités de tirer $p$ éléments parmi $n$ en les ordonnant : $\mathcal{A}_n^p = \frac{n!}{(n-p)!}$.
- Une fois les $p$ éléments tirés, il y a $p!$ manières de les ordonner.
- Il y a donc $C_n^p = \frac{\mathcal{A}_n^p}{p!}$ manières de tirer $p$ éléments parmi $n$ sans les ordonner.

$$C_n^p = \text{Nombre de combinaisons possibles} = \frac{\text{Nombre d'arrangements possibles}}{\text{Nombre de permutations possibles dans cet arrangement}} = \frac{\mathcal{A}_n^p}{p!} = \frac{n!}{p!\,(n-p)!}.$$

## [ch1-s55] Analyse combinatoire : Combinaisons

**Exemple :**

Combien de couleurs peut-on obtenir en mélangeant deux couleurs non identiques des trois couleurs : Rouge, Bleu, Jaune ?

- On considère des échantillons non ordonnés : Rouge + Bleu = Bleu + Rouge.
- Il n'y a pas répétition : Jaune + Jaune ne convient pas.

La réponse est donc : $C_3^2$ mélanges possibles.
$$C_3^2 = \frac{3!}{2!\,1!} = 3.$$

## [ch1-s56] Analyse combinatoire : Combinaisons

**Exemple :**

Dans un jeu de 32 cartes, on tire 4 cartes au hasard. Combien de tirages possibles ?

On a donc $C_{32}^4$ tirages possibles.
$$C_{32}^4 = \frac{32 \times 31 \times 30 \times 29}{4 \times 3 \times 2 \times 1} = 35960.$$

## [ch1-s57] Analyse combinatoire : Combinaisons

**Exemple :**

Nombre de tirages du Loto. Les boules sont numérotées de 1 à 49. On tire 6 boules. Combien le nombre de tirages possibles ?

Un tirage de 6 numéros parmi 49 est une combinaison de 6 parmi 49. Le nombre de tirages possibles vaut donc
$$C_{49}^6 = \frac{49 \times 48 \times 47 \times 48 \times 46 \times 45 \times 44}{6 \times 5 \times 4 \times 3 \times 2 \times 1} = 13983816.$$

## [ch1-s58] Analyse combinatoire : Combinaisons

**Exemple :**

On tire au hasard trois billes d'un sac contenant une bille rouge (R), une bille bleue (B), une bille jaune (J) et une bille verte (V). Déterminer le nombre de combinaisons possibles.

$$\text{Nombre de combinaisons possibles} = \frac{4!}{3!\,(4-3)!} = 4.$$

## [ch1-s59] Analyse combinatoire : Combinaisons

**Définition : Combinaisons avec répétition**

On appelle combinaison avec répétition de $p$ éléments parmi $n$ éléments avec répétition (remise) d'un ensemble $E$ toute disposition non ordonnée de $p$ éléments, non nécessairement distincts, de $E$. Le nombre de combinaison est
$$C_{n+p-1}^p = \frac{(n+p-1)!}{p!\,(n-1)!}.$$

## [ch1-s60] Analyse combinatoire : Combinaisons

**Exemple :**

Combien de combinaisons avec répétition à deux éléments de l'ensemble $\{1, 2, 3\}$ ?

Ce sont $\{1, 1\}$, $\{1, 2\}$, $\{1, 3\}$, $\{2, 2\}$, $\{2, 3\}$ et $\{3, 3\}$, et on a
$$C_{3+2-1}^2 = \frac{(3+2-1)!}{2!\,(3-1)!} = 6.$$

## [ch1-s61] Analyse combinatoire : Combinaisons

**Exemple :**

On tire au hasard trois billes dans une urne qui contient une bille rouge, deux billes bleues distinctes et quatre billes vertes distinctes. Déterminer le nombre de combinaisons possibles si on effectue les tirages avec remise.

$$\text{Nombre de combinaisons possibles} = \frac{(7+3-1)!}{3!\,(7-1)!} = 84.$$

## [ch1-s62] Analyse combinatoire : Combinaisons

**Exemple :**

Après développement et réduction combien de termes comportera $(a + b + c)^3$ ?

On a $(a + b + c)^3 = a^3 + 3a^2b + 3a^2c + 3ab^2 + 6abc + 3ac^2 + b^3 + 3b^2c + 3bc^2 + c^3$.

Le nombre de combinaison de $p = 3$ éléments parmi $n = 3$ éléments avec répétition est $C_{3+3-1}^3 = 10$ (termes).
