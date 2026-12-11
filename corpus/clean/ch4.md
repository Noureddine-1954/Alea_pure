# Chapitre 4 : Variables Aléatoires discrètes

## [ch4-s1] Cours de Probabilités

**Chapitre 4 : Variables Aléatoires**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch4-s2] Plan du chapitre

1. Loi de probabilité d'une variable aléatoire discrète
   - Généralités
   - Loi de probabilité
   - Fonction de répartition
   - Loi d'une fonction d'une v.a.d.
2. Paramètres d'une loi discrète
   - Espérance mathématique
   - Moments
   - Variance - Ecart-type
3. Loi de probabilité d'un couple de v.a.d
   - Lois marginales
   - Lois conditionnelles
   - Indépendance
   - Loi de la somme
   - Loi du produit

## [ch4-s3] Variable aléatoire discrète

**Définition : Variable aléatoire discrète**

Soit un espace probabilisé $(\Omega, \mathcal{P}(\Omega), P)$ associé à une expérience aléatoire. On appelle variable aléatoire discrète, une application $X$, de $\Omega$ dans $X(\Omega) = \{x_1, x_2, \dots, x_n, \dots\}$, ensemble fini ou dénombrable :
$$X : \Omega \to X(\Omega) = \{x_1, x_2, \dots, x_n, \dots\}, \qquad \omega \mapsto X(\omega)$$

$X(\Omega)$ est appelé ensemble des observables.

**Exemple :**

- On jette deux fois un dé ; on s'intéresse à la somme des numéros obtenus.
- On s'intéresse au nombre de lancers d'une pièce pour obtenir "pile".

## [ch4-s4] Loi de probabilité

**Définition (Loi de probabilité)**

La loi de probabilité (ou distribution) de la v.a. discrète $X$ est la fonction :
$$P : X(\Omega) = \{x_1, x_2, \dots, x_n, \dots\} \to [0, 1], \qquad x_i \mapsto P(X = x_i)$$

On note généralement $P(X = x_i) = p_i$,

## [ch4-s5] Loi de probabilité

et on a

1. Si $X$ est une v.a discrète finie, $X(\Omega) = \{x_1, x_2, \dots, x_n\}$. La loi de $X$ est définie par :
$$\begin{cases} p_k = P(X = x_k), \text{ où } 0 \le p_k \le 1 \quad \forall k \in \{1, 2, \dots, n\} \\ \sum_{k=1}^{n} p_k = 1 \\ P(A) = \sum_{x \in A} P(X = x), \quad \forall A \subset X(\Omega) \end{cases}$$
2. Si $X$ est une v.a discrète infinie, sa loi de probabilité est définie par la suite infinie :
$$\begin{cases} p_k = P(X = x_k), \text{ où } 0 \le p_k \le 1 \quad \forall k \in \{1, 2, \dots, n, \dots\} = \mathbb{N} \\ \sum_{k=1}^{+\infty} p_k = 1 \end{cases}$$

## [ch4-s6] Loi de probabilité

**Exemple :**

On lance un dé. On appelle $X$ le numéro obtenu et $Y$ son complément à 6 et $Z = \sup(X, Y)$.

1. Déterminer les ensembles des observables de $X$, $Y$ et $Z$.
2. Déterminer les lois des v.a $X$, $Y$ et $Z$.

Solution :

1. $X(\Omega) = \{1, 2, 3, 4, 5, 6\}$, $Y(\Omega) = \{0, 1, 2, 3, 4, 5\}$ et $Z(\Omega) = \{3, 4, 5, 6\}$.
2. Les lois des v.a $X$, $Y$ et $Z$ sont :

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | - | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 |
| $P(Y = x)$ | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 | 1/6 | - |
| $P(\sup(X, Y) = x)$ | - | - | - | 1/6 | 2/6 | 2/6 | 1/6 |

## [ch4-s7] Loi de probabilité

**Théorème**

$\{(x_i, P_i) / 1 \le i \le n\}$ est la loi de probabilité d'une v.a si et seulement si
$$\begin{cases} 0 \le P_i \le 1 \text{ pour tout } i \in \{1, 2, \dots, n\} \\ \sum_{i=1}^{n} P_i = 1 \end{cases} \tag{1}$$

**Remarque**

La loi de probabilité d'une v.a discrète $X$ est entièrement déterminée par : $X(\Omega)$ et $\{P(X = x_i), x_i \in X(\Omega)\}$.

## [ch4-s8] Loi de probabilité

**Exemple :**

On lance successivement 2 fois une pièce de monnaie. Soit la v.a.d $X$ représentant le nombre de faces obtenues après ces 2 lancements.

1. Donner les valeurs de $X$.
2. Définir la loi de probabilité de $X$.

Solution :

1. On a $\Omega = \{(P; P); (P; F); (F; P); (F; F)\}$ événements équiprobables. $X : \Omega \to \mathbb{R}$ et $X(\Omega) = \{0; 1; 2\}$.
2. Donc

| $x$ | 0 | 1 | 2 |
| --- | --- | --- | --- |
| $P(X = x)$ | $\frac{1}{4}$ | $\frac{1}{2}$ | $\frac{1}{4}$ |

## [ch4-s9] Fonction de répartition

**Définition (Fonction de répartition)**

On appelle fonction de répartition de la v.a. discrète $X$, la fonction
$$F : \mathbb{R} \to [0, 1], \qquad x \mapsto F(x) = P(X \le x)$$
Autrement dit,
$$F(x) = \sum_{x_i \in X(\Omega),\ x_i \le x} P(X = x_i).$$

## [ch4-s10] Fonction de répartition

**Propriété :**

Soit $X$ une v.a finie de fonction de répartition $F$ et de loi $\{p_1, p_2, \dots, p_n\}$, $X(\Omega) = \{x_1, x_2, \dots, x_n\}$, ($x_1 < x_2 < \dots < x_n$), alors

1. $\forall x \in ]-\infty, x_1[$, $F(x) = 0$
2. $\forall x \in [x_k, x_{k+1}[$, $F(x) = p_1 + \dots + p_k$, $1 \le k \le n-1$
3. $\forall x \in [x_n, +\infty[$, $F(x) = 1$
4. $p_k = P(X = x_k) = F(x_k) - F(x_{k-1})$

**Remarque**

Il est parfois plus simple de déterminer la loi d'une v.a.d à partir de sa fonction de répartition en utilisant la propriété iv.

## [ch4-s11] Fonction de répartition

**Exemple :**

On lance successivement 2 fois une pièce de monnaie. Soit la v.a.d $X$ représentant le nombre de faces obtenues après ces 2 lancements. Déterminer la fonction de répartition de $X$.

D'après ce qui précède la loi de probabilité de $X$ est

| $x$ | 0 | 1 | 2 |
| --- | --- | --- | --- |
| $P(X = x)$ | $\frac{1}{4}$ | $\frac{1}{2}$ | $\frac{1}{4}$ |

la fonction de répartition de $X$ est définie comme suit
$$F(x) = \begin{cases} 0 & \text{si } x < 0 \\ 1/4 & \text{si } 0 \le x < 1 \\ 3/4 & \text{si } 1 \le x < 2 \\ 1 & \text{si } x \ge 2 \end{cases}$$

## [ch4-s12] Fonction de répartition

**Exemple :**

Soit la v.a.d $X$ définie par $X(\Omega) = \{1, 2, 3\}$.
$$p_1 = P(X = 1) = \frac{1}{2}, \quad p_2 = P(X = 2) = \frac{1}{3}, \quad p_3 = P(X = 3) = \frac{1}{6}$$

La fonction de répartition de $X$ est donnée par
$$F(x) = \begin{cases} 0 & \text{si } x < 1 \\ 1/2 & \text{si } 1 \le x < 2 \\ 5/6 & \text{si } 2 \le x < 3 \\ 1 & \text{si } x \ge 3 \end{cases}$$

## [ch4-s13] Fonction de répartition

(Figure : graphe de la fonction de répartition de l'exemple précédent.)

La courbe de la fonction de répartition est une courbe en escalier.

## [ch4-s14] Loi d'une fonction d'une v.a.d.

**Définition (Loi d'une fonction d'une v.a.d.)**

Soit $X$ une v.a. discrète et $g$ une fonction. Alors $Y = g(X)$ est une v.a.d.

## [ch4-s15] Loi d'une fonction d'une v.a.d.

**Exemple :**

Soit $X$ une v.a. discrète de loi de probabilité donnée par le tableau suivant :

| $x$ | -2 | -1 | 0 | 1 | 2 |
| --- | --- | --- | --- | --- | --- |
| $P(X = x)$ | 0.1 | 0.1 | 0.3 | 0.2 | 0.3 |

Cherchons la loi de $Y = X^2 + 1$. $Y$ prend les valeurs 1, 2 et 5 avec les probabilités :

- $P(Y = 1) = P(X = 0) = 0.3$
- $P(Y = 2) = P(X = -1) + P(X = 1) = 0.1 + 0.2 = 0.3$
- $P(Y = 5) = P(X = -2) + P(X = 2) = 0.1 + 0.3 = 0.4$

D'où la loi de $Y$ :

| $y$ | 1 | 2 | 5 |
| --- | --- | --- | --- |
| $P(Y = y)$ | 0.3 | 0.3 | 0.4 |

## [ch4-s16] Espérance mathématique

**Définition : Espérance mathématique**

Soit $X$ une v.a discrète avec $X(\Omega) = \{x_1, \dots, x_n\}$. On appelle espérance mathématique de $X$ l'expression suivante :
$$E(X) = \sum_{k=1}^{n} x_k P(X = x_k)$$

L'espérance mathématique de $X$ représente sa valeur moyenne.

**Définition :**

Une v.a $X$ est dite centrée si et seulement si son espérance est nulle : $E(X) = 0$. Si $X$ admet une espérance alors la v.a $X - E(X)$ est centrée.

## [ch4-s17] Espérance mathématique

**Exemple :**

Soit $X(\Omega) = \{1, 2, 3\}$, $P(X = 1) = \frac{1}{2}$, $P(X = 2) = \frac{1}{3}$, $P(X = 3) = \frac{1}{6}$. Calculer l'espérance de $X$.

On a
$$E(X) = \sum_{k=1}^{3} k P(X = k) = 1 \times \frac{1}{2} + 2 \times \frac{1}{3} + 3 \times \frac{1}{6} = \frac{5}{3}$$

## [ch4-s18] Espérance mathématique

**Propriétés :**

Soit $X$ une v.a discrète

- Si $g$ est une application, alors $Y = g(X)$ est une v.a et on a :
$$E(Y) = \sum_{k=1}^{n} g(x_k) P(X = x_k)$$
- Propriété de linéarité : Si $X$ et $Y$ sont deux v.a, alors on a
$$E(aX + bY) = aE(X) + bE(Y), \quad \forall a, b \in \mathbb{R}$$

## [ch4-s19] Moments

**Définition : Moments**

Soit $X$ une v.a discrète.

- On appelle moment d'ordre $r$ de $X$ l'expression suivante :
$$m_r = E(X^r) = \sum_{k=1}^{n} x_k^r P(X = x_k)$$
Remarquons que le moment d'ordre 1 est l'espérance mathématique $m_1 = E(X)$.
- On appelle moment centré d'ordre $r$ de $X$ l'expression suivante :
$$\mu_r(X) = E[(X - E(X))^r] = \sum_{k=1}^{n} (x_k - E(X))^r P(X = x_k)$$
Remarquons que le moment centré d'ordre 1 est nul : $\mu_1 = 0$.

## [ch4-s20] Variance - Ecart-type

**Définition : Variance**

On appelle variance de la v.a $X$ le réel positif
$$V(X) = E[(X - E(X))^2] = E(X^2) - E(X)^2 = \sigma^2(X) = \mu_2$$

La variance n'est autre que $\mu_2$ le moment centré d'ordre 2 de la v.a. $X$. Une v.a $X$ est dite réduite si et seulement si sa variance est égale à 1 : $V(X) = 1$.

**Définition : Ecart-type**

On appelle écart-type de la v.a $X$ le réel positif
$$\sigma(X) = \sqrt{V(X)} = \sqrt{E[(X - E(X))^2]}$$

Si $X$ admet une variance alors la v.a $\frac{X}{\sigma(X)}$ est réduite. De plus la v.a $\frac{X - E(X)}{\sigma(X)}$ est centrée réduite.

## [ch4-s21] Variance - Ecart-type

**Propriété :**

Soit $X$ une v.a et $a, b \in \mathbb{R}$.

- Si $X$ est une constante alors $V(X) = 0$.
- $V(aX + b) = a^2 V(X)$.
- $\sigma(aX + b) = |a| \sigma(X)$.

## [ch4-s22] Variance - Ecart-type

**Exemple :**

Soient $X$ et $Y$ deux v.a.d

| $x$ | 0 | 1 |
| --- | --- | --- |
| $P(X = x)$ | 3/10 | 7/10 |

| $y$ | 0 | 1 | 2 |
| --- | --- | --- | --- |
| $P(Y = y)$ | 1/3 | 1/2 | 1/6 |

Calculer $E(X)$, $E(Y)$, $V(X)$, $V(Y)$.

## [ch4-s23] Variance - Ecart-type

$$E(X) = \sum_{k=0}^{1} k P(X = k) = \frac{7}{10}, \qquad E(X^2) = \sum_{k=0}^{1} k^2 P(X = k) = \frac{7}{10}$$
$$V(X) = E(X^2) - E(X)^2 = \frac{7}{10}\left(1 - \frac{7}{10}\right) = \frac{21}{100}$$
$$E(Y) = \sum_{k=0}^{2} k P(Y = k) = \frac{1}{2} + \frac{2}{6} = \frac{5}{6}, \qquad E(Y^2) = \sum_{k=0}^{2} k^2 P(Y = k) = \frac{1}{2} + \frac{4}{6} = \frac{7}{6}$$
$$V(Y) = E(Y^2) - E(Y)^2 = \frac{7}{6} - \frac{25}{36} = \frac{17}{36}$$

## [ch4-s24] Loi de probabilité d'un couple de v.a.d

Soient $X$, $Y$ deux v.a telles que : $X(\Omega) = \{x_1, x_2, \dots, x_r\}$ et $Y(\Omega) = \{y_1, y_2, \dots, y_s\}$.

**Définition (Loi de probabilité d'un couple de v.a.d)**

On appelle loi de probabilité du couple $(X, Y)$ ou loi conjointe de $X$ et $Y$ l'ensemble
$$\{p_{kl},\ k = 1, 2, \dots, r \text{ et } l = 1, 2, \dots, s\}$$
où
$$p_{kl} = P((X = x_k) \cap (Y = y_l)) = P(X = x_k, Y = y_l),$$
avec $x_k \in X(\Omega)$ et $y_l \in Y(\Omega)$ et $p_{kl}$ est la probabilité pour que $X$ prenne la valeur $x_k$ et $Y$ prenne la valeur $y_l$,

## [ch4-s25] Loi de probabilité d'un couple de v.a.d

| $X \backslash Y$ | $y_1$ | $\cdots$ | $y_l$ | $\cdots$ | $y_s$ |
| --- | --- | --- | --- | --- | --- |
| $x_1$ | $p_{11}$ | $\cdots$ | $p_{1l}$ | $\cdots$ | $p_{1s}$ |
| $\vdots$ | $\vdots$ | | $\vdots$ | | $\vdots$ |
| $x_k$ | $p_{k1}$ | $\cdots$ | $p_{kl}$ | $\cdots$ | $p_{ks}$ |
| $\vdots$ | $\vdots$ | | $\vdots$ | | $\vdots$ |
| $x_r$ | $p_{r1}$ | $\cdots$ | $p_{rl}$ | $\cdots$ | $p_{rs}$ |

et on a
$$\sum_{k=1}^{r} \sum_{l=1}^{s} p_{kl} = \sum_{l=1}^{s} \sum_{k=1}^{r} p_{kl} = 1.$$

## [ch4-s26] Loi de probabilité d'un couple de v.a.d

**Exemple :**

Un sac contient 4 boules numérotées de 1 à 4. On tire successivement deux boules avec remise et on note $X_1$ et $X_2$ les nombres obtenus. Soient les v.a $X = X_1$ et $Y = X_1 - X_2$. $X_1(\Omega) = X_2(\Omega) = X(\Omega) = \{1, 2, 3, 4\}$ et $Y(\Omega) = \{-3, -2, -1, 0, 1, 2, 3\}$ et $P$ la probabilité uniforme sur $\Omega$.

Déterminer les lois conjointes de $(X_1, X_2)$ et de $(X, Y)$.

$$P[(X_1 = i) \cap (X_2 = j)] = P[X_1 = i, X_2 = j] = P[(i, j)] = \frac{1}{16}, \quad \forall (i, j) \in \{1, 2, 3, 4\}^2.$$
$$P(X = 2, Y = -2) = P[(2, 4)] = \frac{1}{16} \quad \text{et} \quad P[(X = 3) \cap (Y = 0)] = P[(3, 3)] = \frac{1}{16}.$$
$$P(X = 1, Y = 1) = P(\emptyset) = 0$$

## [ch4-s27] Loi de probabilité d'un couple de v.a.d

| $X_1 \backslash X_2$ | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| 1 | 1/16 | 1/16 | 1/16 | 1/16 |
| 2 | 1/16 | 1/16 | 1/16 | 1/16 |
| 3 | 1/16 | 1/16 | 1/16 | 1/16 |
| 4 | 1/16 | 1/16 | 1/16 | 1/16 |

| $Y \backslash X$ | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| -3 | 1/16 | 0 | 0 | 0 |
| -2 | 1/16 | 1/16 | 0 | 0 |
| -1 | 1/16 | 1/16 | 1/16 | 0 |
| 0 | 1/16 | 1/16 | 1/16 | 1/16 |
| 1 | 0 | 1/16 | 1/16 | 1/16 |
| 2 | 0 | 0 | 1/16 | 1/16 |
| 3 | 0 | 0 | 0 | 1/16 |

## [ch4-s28] Loi de probabilité d'un couple de v.a.d

**Théorème**

$\{((x_i, y_j), P_{ij}) / 1 \le i \le r \text{ et } 1 \le j \le s\}$ est la loi de probabilité d'un couple de v.a.d si et seulement si :
$$\begin{cases} 0 \le P_{ij} \le 1 \text{ pour tout } (i, j) \in \{1, 2, \dots, r\} \times \{1, 2, \dots, s\} \\ \sum_{i=1}^{r} \sum_{j=1}^{s} P_{ij} = 1 \end{cases}$$

## [ch4-s29] Lois marginales

**Définition (Lois marginales)**

- Les v.a $X$ et $Y$ sont appelées variables marginales du couple $(X, Y)$.
- La loi de la v.a $X$ (resp. $Y$) du couple $(X, Y)$ est appelée la loi marginale de $X$ (resp. $Y$).

Notation : La probabilité $P(X = x_i)$ est notée $p_{i\cdot}$ et $P(Y = y_j)$ est notée $p_{\cdot j}$.

## [ch4-s30] Lois marginales

**Propriété :**

Si $X(\Omega) = \{x_1, x_2, \dots, x_r\}$ et $Y(\Omega) = \{y_1, y_2, \dots, y_s\}$, alors
$$\forall i \in \{1, 2, \dots, r\}, \quad p_{i\cdot} = P(X = x_i) = \sum_{j=1}^{s} P(X = x_i, Y = y_j)$$
$$\forall j \in \{1, 2, \dots, s\}, \quad p_{\cdot j} = P(Y = y_j) = \sum_{i=1}^{r} P(X = x_i, Y = y_j)$$
$$\sum_{i,j=1}^{r,s} P(X = x_i, Y = y_j) = 1$$

## [ch4-s31] Lois marginales

**Exemple :**

Reprenons l'exemple précédent. Déterminer les lois marginales de $X$ et $Y$.

La loi marginale de $X$ coïncide avec la loi de $X_1$ déterminée directement, en ne considérant que le premier tirage d'une boule dans le sac contenant les 4 boules.

| $x_i$ | -3 | -2 | -1 | 0 | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $p_{i\cdot} = P(X = x_i)$ | - | - | - | - | 1/4 | 1/4 | 1/4 | 1/4 |
| $p_{\cdot j} = P(Y = y_j)$ | 1/16 | 2/16 | 3/16 | 4/16 | 3/16 | 2/16 | 1/16 | - |

## [ch4-s32] Lois conditionnelles

**Définition (Lois conditionnelles)**

Soient $X$ une v.a.d sur $\Omega$ telle que $X(\Omega) = \{x_1, x_2, \dots, x_r\}$ et soit $A$ un événement de probabilité non nulle, $P(A) > 0$. Pour $k = 1, \dots, r$, la loi conditionnelle de $(X = x_k)$ sachant $A$ est :
$$P[(X = x_k)/A] = \frac{P[(X = x_k) \cap A]}{P(A)}, \quad \text{pour tout } k \in \{1, \dots, n\}$$

## [ch4-s33] Lois conditionnelles

**Remarque :**

On a
$$\sum_{k=1}^{r} P[(X = x_k)/A] = 1.$$

Cas particulier : Si $Y$ est une v.a sur $\Omega$ telle que $Y(\Omega) = \{y_1, y_2, \dots, y_s\}$, pour $k = 1, \dots, r$, la loi conditionnelle de $(X = x_k)$ sachant $(Y = y_l)$ est
$$P[(X = x_k)/(Y = y_l)] = \frac{P(X = x_k, Y = y_l)}{P(Y = y_l)}, \quad \text{pour tout } k \in \{1, \dots, n\}$$

## [ch4-s34] Lois conditionnelles

**Exemple :**

Reprenons l'exemple précédent. Déterminer la loi conditionnelle de $X$ sachant $(Y = -2)$.
$$P(X = 1 / Y = -2) = \frac{P(X = 1, Y = -2)}{P(Y = -2)} = \frac{1/16}{2/16} = \frac{1}{2}$$

| $x_k$ | 1 | 2 | 3 | 4 |
| --- | --- | --- | --- | --- |
| $P[(X = x_k)/(Y = -2)]$ | 1/2 | 1/2 | 0 | 0 |

## [ch4-s35] Indépendance

Deux v.a.d sont indépendantes si la loi de l'une n'est pas influencée par la loi de l'autre.

**Définition (Indépendance)**

Les v.a.d $X$ et $Y$ sont dites indépendantes si $\forall (x, y) \in X(\Omega) \times Y(\Omega)$
$$P(X = x, Y = y) = P(X = x)P(Y = y)$$

## [ch4-s36] Indépendance

**Exemple**

- Les v.a $X_1$ et $X_2$ de l'exemple (26) sont indépendantes ! car les deux tirages sont indépendants puisqu'ils se font avec remise.
- Les v.a $X$ et $Y$ de l'exemple (26) ne sont pas indépendantes ! car $P(X = 3, Y = 3) = 0$, et $P(X = 3)P(Y = 3) = \frac{1}{4} \times \frac{1}{16} \neq 0$.

## [ch4-s37] Loi de la somme

**Définition (Loi de la somme)**

Soient $X$ et $Y$ deux v.a. La loi de $X + Y$ est définie par :
$$P(X + Y = z) = \sum_{x \in X} P(X = x, Y = z - x) = \sum_{y \in Y} P(X = z - y, Y = y)$$

Si $X$ et $Y$ sont indépendantes
$$P(X + Y = z) = \sum_{x \in X} P(X = x)P(Y = z - x) = \sum_{y \in Y} P(X = z - y)P(Y = y)$$

## [ch4-s38] Loi de la somme

**Exemple :**

Reprenons l'exemple précédent et cherchons la loi de $Z = X_1 + X_2$, $Z(\Omega) = \{2, 3, 4, 5, 6, 7, 8\}$.
$$P(X_1 + X_2 = 5) = P[(X_1 = 1, X_2 = 4)] + P[(X_1 = 2, X_2 = 3)] + P[(X_1 = 3, X_2 = 2)] + P[(X_1 = 4, X_2 = 1)] = \frac{1}{16} + \frac{1}{16} + \frac{1}{16} + \frac{1}{16} = \frac{4}{16}$$

| $z$ | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| $P_z$ | 1/16 | 2/16 | 3/16 | 4/16 | 3/16 | 2/16 | 1/16 |

## [ch4-s39] Loi du produit

**Définition (Loi du produit)**

Soient $X$ et $Y$ deux v.a. La loi de $X \times Y$ est définie par
$$P(X \times Y = z) = \sum_{x \times y = z / (x, y) \in X \times Y} P(X = x, Y = y)$$

Si $X$ et $Y$ sont indépendantes
$$P(X \times Y = z) = \sum_{x \times y = z / (x, y) \in X \times Y} P(X = x)P(Y = y)$$

## [ch4-s40] Loi du produit

**Exemple :**

Reprenons le même exemple et cherchons la loi de $Z = X_1 \times X_2$, $Z(\Omega) = \{1, 2, 3, 4, 6, 8, 9, 12, 16\}$.
$$P(X_1 \times X_2 = 4) = P[(X_1 = 1, X_2 = 4)] + P[(X_1 = 2, X_2 = 2)] + P[(X_1 = 4, X_2 = 1)] = \frac{1}{16} + \frac{1}{16} + \frac{1}{16} = \frac{3}{16}$$

| $z$ | 1 | 2 | 3 | 4 | 6 | 8 | 9 | 12 | 16 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $P_z$ | 1/16 | 2/16 | 2/16 | 3/16 | 2/16 | 2/16 | 1/16 | 2/16 | 1/16 |

## [ch4-s41] Covariance et corrélation

**Définition : Covariance**

On appelle covariance des v.a $X$ et $Y$ le réel
$$\operatorname{Cov}(X, Y) = E[(X - E(X))(Y - E(Y))] = E(XY) - E(X)E(Y)$$

**Définition : Coefficient de corrélation**

On appelle coefficient de corrélation des v.a $X$ et $Y$ le réel compris entre $-1$ et $1$
$$\rho(X, Y) = \frac{\operatorname{Cov}(X, Y)}{\sigma(X)\sigma(Y)}$$

## [ch4-s42] Covariance et corrélation

**Propriétés :**

Soient $X$ et $Y$ deux v.a et $a, b \in \mathbb{R}$.

- $E(aX + bY) = aE(X) + bE(Y)$, $\forall a, b \in \mathbb{R}$ (propriété de linéarité)
- Si $X$ et $Y$ sont deux v.a indépendantes, alors on a : $E(XY) = E(X)E(Y)$
- $V(X + Y) = V(X) + V(Y) + 2\operatorname{Cov}(X, Y)$.
- $V(X - Y) = V(X) + V(Y) - 2\operatorname{Cov}(X, Y)$.
- $V(aX + bY) = a^2 V(X) + b^2 V(Y) + 2ab\operatorname{Cov}(X, Y)$.
- $\operatorname{Cov}(aX_1 + bX_2, Y) = a\operatorname{Cov}(X_1, Y) + b\operatorname{Cov}(X_2, Y)$.
- $-1 \le \rho(X, Y) \le 1$.

## [ch4-s43] Covariance et corrélation

**Exemple :**

Soit $(X, Y)$ un couple de loi conjointe

| $X \backslash Y$ | 0 | 1 | 2 | $P(X = x)$ |
| --- | --- | --- | --- | --- |
| 0 | 1/20 | 1/4 | 0 | 3/10 |
| 1 | 17/60 | 1/4 | 1/6 | 7/10 |
| $P(Y = y)$ | 1/3 | 1/2 | 1/6 | |

Calculer $E(X)$, $E(Y)$, $V(X)$, $V(Y)$, $V(X + Y)$ et $\operatorname{Cov}(X, Y)$.

## [ch4-s44] Covariance et corrélation

$$E(X) = \sum_{k=0}^{1} k P(X = k) = \frac{7}{10}, \qquad E(X^2) = \sum_{k=0}^{1} k^2 P(X = k) = \frac{7}{10}$$
$$V(X) = E(X^2) - E(X)^2 = \frac{7}{10}\left(1 - \frac{7}{10}\right) = \frac{21}{100}$$
$$E(Y) = \sum_{k=0}^{2} k P(Y = k) = \frac{1}{2} + \frac{2}{6} = \frac{5}{6}, \qquad E(Y^2) = \sum_{k=0}^{2} k^2 P(Y = k) = \frac{1}{2} + \frac{4}{6} = \frac{7}{6}$$
$$V(Y) = E(Y^2) - E(Y)^2 = \frac{7}{6} - \frac{25}{36} = \frac{17}{36}$$

## [ch4-s45] Covariance et corrélation

$$E(XY) = \sum_{k=0}^{1} \sum_{l=0}^{2} kl P(X = k)P(Y = l) = \frac{1}{4} + \frac{2}{6} = \frac{7}{12}$$
$$E(X)E(Y) = \frac{7}{10} \times \frac{5}{6} = \frac{7}{12}$$

d'où $E(XY) = E(X)E(Y) \Rightarrow \operatorname{Cov}(X, Y) = 0$ et $V(X + Y) = V(X) + V(Y)$.

$P(X = 0, Y = 2) = 0 \neq P(X = 0)P(Y = 2) = \frac{3}{10} \times \frac{1}{6} = \frac{1}{20}$. Donc $X$ et $Y$ ne sont pas indépendantes.

**Conclusion :**
$$\left.\begin{aligned} V(X + Y) &= V(X) + V(Y) \\ E(XY) &= E(X)E(Y) \\ \operatorname{Cov}(X, Y) &= 0 \end{aligned}\right\} \not\Rightarrow X \text{ et } Y \text{ sont indépendantes}$$

## [ch4-s46] Covariance et corrélation

**Propriété :**

Si deux v.a $X$ et $Y$ sont indépendantes, alors $\operatorname{Cov}(X, Y) = 0$, $E(XY) = E(X)E(Y)$ et $V(X + Y) = V(X) + V(Y)$. La réciproque est fausse.
