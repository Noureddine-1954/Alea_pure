# Chapitre 3 : Variables Aléatoires

## [ch3-s1] Cours de Probabilités

**Chapitre 3 : Variables Aléatoires**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch3-s2] Objectifs du chapitre

1. Ce chapitre est consacré à l'introduction de la notion de variable aléatoire réelle.
2. Nous travaillons toujours dans un espace de probabilité $(\Omega, \mathcal{T}, P)$, modélisant le phénomène aléatoire étudié.

## [ch3-s3] Plan du chapitre

1. Introduction
2. Définition d'une variable aléatoire
   - Définition
   - Définition formelle d'une v.a.
3. Loi de probabilité d'une variable aléatoire
   - Loi de probabilité
   - Etablir une loi de probabilité
   - Fonction de répartition
4. Différents types de variables aléatoires

## [ch3-s4] Introduction

- Dans la plupart des phénomènes aléatoires, le résultat d'une épreuve peut se traduire par une « grandeur » mathématique, très souvent représentée par un nombre entier ou un nombre réel.
- La notion mathématique qui représente efficacement ce genre de situation concrète est celle de variable aléatoire (notée également v.a.).

## [ch3-s5] Variable aléatoire

**Définition : Variable aléatoire**

Etant donné un espace probabilisé d'espace fondamental $\Omega$ et de mesure de probabilité $P$, une variable aléatoire (v.a) $X$ est un nombre réel que l'on associe à chaque élément $\omega$ de l'ensemble $\Omega$ ; représentant le résultat d'une expérience aléatoire. $X$ est donc une application définie de $\Omega$ dans $\mathbb{R}$ comme :
$$X : \Omega \to \mathbb{R}, \qquad \omega \mapsto X(\omega) = x$$

$X$ est la variable aléatoire réelle et $x$ est une réalisation de cette v.a.

## [ch3-s6] Variable aléatoire

(Figure : l'ensemble $\Omega$ avec des éléments $\omega_1, \omega_2, \dots, \omega_n$ envoyés par des flèches $X$ vers des points $x_i$, $x_j$ de la droite $\mathbb{R}$.)

- A chaque évènement élémentaire $\omega$ de $\Omega$ correspond un nombre réel $x$ associé à la variable aléatoire $X$.
- Comme l'indique le graphe, il n'y a pas obligatoirement autant de valeurs possibles prises par la variable aléatoire $X$ que d'évènements élémentaires.
- La valeur $x$ correspond à la réalisation de la variable $X$ pour l'évènement élémentaire $\omega$.

## [ch3-s7] Variable aléatoire

**Exemple**

Considérons la constitution d'une fratrie de deux enfants et la variable aléatoire
$$X = \text{" nombre de filles dans la famille "}$$

- Déterminer les évènements élémentaires de $\Omega$.
- Déterminer les valeurs possibles prises par la variable aléatoire $X$.

Solution :

- l'espace fondamental est constitué des évènements élémentaires suivants : $\Omega = \{GG, GF, FG, FF\}$
- Les valeurs possibles prises par la variable aléatoire $X$ sont : $X(\Omega) = \{0, 1, 1, 2\} = \{0, 1, 2\}$

## [ch3-s8] Variable aléatoire

**Exemple**

L'expérience consiste à jeter trois pièces de monnaie simultanément. Soit $X$ = " nombre de faces obtenues ".

- Déterminer les évènements élémentaires de $\Omega$.
- Déterminer les valeurs possibles prises par la variable aléatoire $X$.

Solution :

- l'espace fondamental est constitué des évènements élémentaires suivants :
$$\Omega = \{PPP, PPF, PFP, PFF, FPP, FPF, FFP, FFF\}$$
- Les valeurs possibles prises par la variable aléatoire $X$ sont : $X(\Omega) = \{0; 1; 2; 3\}$.

## [ch3-s9] Variable aléatoire

**Exemple**

On lance un dé. On appelle $X$ le numéro obtenu, $Y$ son complément à 6 et $Z = \sup(X, Y)$.

- Déterminer les évènements élémentaires de $\Omega$.
- Déterminer les valeurs possibles prises par les variables aléatoires $X$, $Y$ et $Z$.

Solution :

- On a $\Omega = \{1, 2, 3, 4, 5, 6\}$.
- On a

| $\omega$ | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- |
| $X(\omega)$ | 1 | 2 | 3 | 4 | 5 | 6 |
| $Y(\omega)$ | 5 | 4 | 3 | 2 | 1 | 0 |
| $\sup(X, Y)$ | 5 | 4 | 3 | 4 | 5 | 6 |

## [ch3-s10] Variable aléatoire

**Exemple :**

On lance un dé après avoir misé 1\$. Si le résultat est un 5 ou un 6 on double la mise sinon on la perd.

- Question : Comment calculer la probabilité de gagner 1\$.

Dans ce cas :

- $\Omega = \{1, 2, 3, 4, 5, 6\}$
- $\operatorname{Card}(\Omega) = 6$ et $\operatorname{Card}(\mathcal{P}(\Omega)) = 2^6$
- Soit $X$ la v.a. qui associe à tout résultat du dé un gain :
$$\begin{cases} X(1) = X(2) = X(3) = X(4) = -1 \\ X(5) = X(6) = (2 - 1) = 1 \end{cases}$$
L'ensemble des valeurs possibles de $X$ noté $X(\Omega)$ : $X(\Omega) = \{-1, 1\}$.
- Réponse : Définir une probabilité sur $X(\Omega)$, notée $\mathbb{P}$, en retournant dans l'espace probabilisé $(\Omega, \mathcal{T}, P)$, i.e. utiliser $P(\text{Le résultat du dé est 5 ou 6})$ pour estimer $\mathbb{P}(1)$.

## [ch3-s11] Variable aléatoire : Définition formelle d'une v.a.

**Objectif**

- On a un espace probabilisé $(\Omega, \mathcal{T}, P)$ et l'application $X \to \mathbb{R}$.
- On veut pouvoir probabiliser des événements sur l'espace d'arrivée : $\mathbb{R}$.

**Solution**

- Construire un espace probabilisé sur $\mathbb{R}$ muni de sa tribu usuelle $\mathcal{B}(\mathbb{R})$. On notera $\mathbb{P}$ la mesure de probabilité sur $(\mathbb{R}, \mathcal{B}(\mathbb{R}))$.
- La tribu $\mathcal{B}(\mathbb{R})$ est appelée tribu des boréliens, en hommage à Émile Borel. Cette tribu est engendrée par les intervalles de la forme
$$]-\infty, a[, \quad a \in \mathbb{R}$$

## [ch3-s12] Variable aléatoire : Définition formelle d'une v.a.

(Diagramme : $(\Omega, \mathcal{T}, P)$ est envoyé par $X$ sur $(\mathbb{R}, \mathcal{B}, \mathbb{P})$. En haut, $\mathcal{T} \xrightarrow{P} [0, 1]$ avec $X^{-1}(B) = A \mapsto P(A)$ ; en bas, $\mathcal{B}(\mathbb{R}) \xrightarrow{\mathbb{P}} [0, 1]$ avec $B \mapsto \mathbb{P}(B)$ ; une flèche relie $\mathcal{B}(\mathbb{R})$ à $X^{-1}(B)$.)

## [ch3-s13] Variable aléatoire : Définition formelle d'une v.a.

$$\forall B \in \mathcal{B}(\mathbb{R}), \quad \mathbb{P}(B) = P(X^{-1}(B)) = P(\{\omega_i \in \Omega \mid X(\omega_i) \in B\})$$

On dit que $\mathbb{P}(B)$ est la mesure par $P$ de l'image réciproque de $B$ par $X$, i.e. l'ensemble des antécédents de $B$. Cette image réciproque doit être un élément de $\mathcal{T}$ pour qu'on puisse lui appliquer la mesure de probabilité $P$.

**Définition**

Soient $(\Omega, \mathcal{T})$ un espace probabilisable et $X$ une application de $\Omega$ vers $\mathbb{R}$. $X$ est dite mesurable si et seulement si :
$$\forall B \in \mathcal{B}(\mathbb{R}), \quad X^{-1}(B) \in \Omega$$

## [ch3-s14] Variable aléatoire : Définition formelle d'une v.a.

- Une variable aléatoire réelle est une application mesurable d'un espace probabilisable quelconque dans $(\mathbb{R}, \mathcal{B}(\mathbb{R}))$.
- Pour alléger les notations :
  - L'événement $X^{-1}(B) = \{\omega \in \Omega \mid X(\omega) \in B\}$ sera noté par $\{X \in B\}$
  - L'événement $X \in ]-\infty, a[$ sera noté par $\{X < a\}$
  - L'événement $X \in ]a, b[$ sera noté par $\{a < X < b\}$
  - L'événement $X \in \{a\}$ sera noté par $\{X = a\}$
- On a donc $\mathbb{P}(B) = P(X^{-1}(B)) = P(\{X \in B\})$.
- On appellera loi de $X$ la donnée de la probabilité $\mathbb{P}$ sur $(\mathbb{R}, \mathcal{B}(\mathbb{R}))$.

## [ch3-s15] Variable aléatoire : Définition formelle d'une v.a.

Avec l'exemple du lancé de dé précédent nous avons $\Omega = \{1, 2, 3, 4, 5, 6\}$.

Posons $X : \Omega \to \mathbb{R}$ la v.a. gain définie par
$$\begin{cases} X(\omega_i) = -1 & \text{si } \omega_i \in \{1, 2, 3, 4\} = P \\ X(\omega_i) = +1 & \text{si } \omega_i \in \{5, 6\} = G \end{cases}$$

Il est équivalent d'écrire
$$\begin{cases} (X = -1) = X^{-1}(P) \\ (X = +1) = X^{-1}(G) \end{cases}$$

Nous avons
$$\begin{cases} \mathbb{P}(X = -1) = \frac{2}{3}, \quad \mathbb{P}(X = 1) = \frac{1}{3} \\ \sum_{x \in \Omega(X) = \{-1, 1\}} \mathbb{P}(X = x) = \sum_{x \in \Omega(X) = \{-1, 1\}} \mathbb{P}(\{x\}) \end{cases}$$

## [ch3-s16] Variable aléatoire

**Propriété :**

Soient $X$ et $Y$ deux variables aléatoires sur $\Omega$ et $\lambda \in \mathbb{R}$. Alors $X + Y$, $X - Y$, $\lambda X$, $XY$, $\sup(X, Y)$ et $\inf(X, Y)$ sont aussi des variables aléatoires sur $\Omega$.

## [ch3-s17] Loi de probabilité

**Définition (Loi de probabilité)**

Soit $\Omega$ un univers muni d'une probabilité $P$, et soit $X$ une v.a. On appelle loi de probabilité de $X$, notée $P_X$, l'application qui à toute partie $A$ de $\mathbb{R}$ associe
$$P_X(A) = P(\{\omega \in \Omega : X(\omega) \in A\}).$$

**Remarque :**

Dans la suite du cours, on utilisera la notation abrégée : $P(\{\omega \in \Omega : X(\omega) \in A\}) = P(X \in A)$. De même, on notera $P(X = x)$ la probabilité $P(\{\omega \in \Omega : X(\omega) = x\})$.

## [ch3-s18] Etablir une loi de probabilité

On considère une expérience aléatoire dont l'ensemble des issues est un ensemble de nombres $\{x_1, x_2, \dots, x_n\}$. Ces nombres sont les valeurs possibles d'une variable aléatoire $X$. Soit $p_i$ la probabilité de l'issue $x_i$.

Établir la loi de probabilité de $X$, c'est attribuer à chacun des nombres $x_i$ la probabilité $p_i$. Cette loi est représentée sous forme d'un tableau :

| Valeur possible | $x_1$ | $x_2$ | $\dots$ | $x_n$ | |
| --- | --- | --- | --- | --- | --- |
| Probabilité | $p_1$ | $p_2$ | $\dots$ | $p_n$ | 1 |

## [ch3-s19] Etablir une loi de probabilité

**Remarque :**

- Pour établir une loi de probabilité, on commence par déterminer correctement toutes les valeurs possibles, puis on calcule pour chaque valeur sa probabilité.
- On doit avoir $p_1 + p_2 + \dots + p_n = 1$.

## [ch3-s20] Etablir une loi de probabilité

**Exemple :**

On tire une carte d'un jeu de 32. L'as de cœur rapporte 10 \$, un roi, une dame ou un valet rapporte 5 \$, un dix 1 \$ et les autres cartes ne rapportent rien. On appelle $X$ les gains possibles. On a $X(\Omega) = \{0, 1, 5, 10\}$.

| Gain possible | 10 | 5 | 1 | 0 | |
| --- | --- | --- | --- | --- | --- |
| Probabilité | $\frac{1}{32}$ | $\frac{12}{32}$ | $\frac{4}{32}$ | $\frac{15}{32}$ | 1 |

## [ch3-s21] Fonction de répartition

**Définition : Fonction de répartition**

On appelle fonction de répartition d'une v.a $X$, la fonction réelle $F$ définie par :
$$F : \mathbb{R} \to [0, 1], \qquad x \mapsto F(x) = P(X \le x)$$

**Propriétés :**

Soit $F$ la fonction de répartition de la v.a. $X$, on a

- $\forall x \in \mathbb{R}$, $0 \le F(x) \le 1$,
- $F$ est croissante,
- $F$ est continue à droite : $\forall x_0 \in \mathbb{R}$, on a $\lim_{x \to x_0^+} F(x) = F(x_0)$,
- $\lim_{x \to -\infty} F(x) = 0$ et $\lim_{x \to +\infty} F(x) = 1$.

Réciproquement, toute fonction $F$ définie sur $\mathbb{R}$ et vérifiant les 4 propriétés ci-dessus est une fonction de répartition d'une v.a réelle.

- $\forall (a, b) \in \mathbb{R}^2$, $a < b$, $P(a < X \le b) = F(b) - F(a)$
- $\forall a \in \mathbb{R}$, $P(X > a) = 1 - F(a)$

## [ch3-s22] Différents types de variables aléatoires

On distingue deux types de v.a, discrète et continue.

- $X(\Omega)$, l'ensemble des possibilités, est fini ou dénombrable, on dit que $X$ est une v.a discrète, c'est à dire, $X$ ne prend que des valeurs numériques isolées.
- $X(\Omega)$, l'ensemble des possibilités, est un intervalle ou une réunion d'intervalles de $\mathbb{R}$ ou $\mathbb{R}$, on dit que $X$ est une v.a continue.
