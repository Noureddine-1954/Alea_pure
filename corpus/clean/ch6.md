# Chapitre 6 : Variables aléatoires continues

## [ch6-s1] Cours de Probabilités

**Chapitre 6 : Variables aléatoires continues**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch6-s2] Plan du chapitre

1. Loi de probabilité d'une variable aléatoire continue
2. Paramètres d'une loi continue
3. Paramètres d'une loi de probabilité d'un vecteur de v.a.c
4. Loi uniforme
5. Loi exponentielle
6. Loi Gamma
7. Loi Normale ou Gaussienne
8. Convergences
9. Approximation

## [ch6-s3] Variable aléatoire continue

**Définition :**

Une variable aléatoire est une application de l'univers (l'ensemble des possibilités) dans $\mathbb{R}$
$$X : \Omega \to \mathbb{R}, \qquad \omega \mapsto X(\omega)$$
La variable aléatoire est dite continue si l'ensemble $X(\Omega)$ est un intervalle ou une réunion d'intervalles de $\mathbb{R}$.

## [ch6-s4] Problèmes que soulève cette définition

- La description d'une loi continue diffère de celle des lois discrètes puisque pour une variable aléatoire continue $X$, la probabilité que $X$ prenne une valeur bien précise est nulle.
- En effet, la probabilité associée à l'évènement $\{X = x\}$ est nulle, $P(X = x) = 0$, car il est impossible d'observer exactement cette valeur.
- Il y a en effet une infinité de valeurs dans $\mathbb{R}$ ou dans un intervalle, et au regard de toutes ces valeurs précises, le poids de la valeur particulière est tellement insignifiant.
- Ex : si $X$ = taille d'un individu, alors $P(X = 1.8245756) = 0$.
- Il n'est ainsi pas possible de définir la loi de $X$ par la donnée des probabilités des événements élémentaires.

## [ch6-s5] Problèmes que soulève cette définition

- Par contre, il est possible de déduire les probabilités que $X$ prenne des valeurs dans une partie de $\mathbb{R}$.
- On considère alors la probabilité que la variable aléatoire $X$ prenne des valeurs comprises dans un intervalle $[x_1, x_2]$ tel que $P(x_1 \le X \le x_2)$.
- Lorsque cet intervalle $[x_1, x_2]$ tend vers 0, la valeur prise par $X$ tend alors vers une fonction que l'on appelle fonction densité de probabilité ou densité de probabilité.

## [ch6-s6] Variable aléatoire continue : Densité de probabilité

**Définition : Densité de probabilité**

On appelle densité de probabilité toute application :
$$f : \mathbb{R} \to \mathbb{R}, \qquad x \mapsto f(x)$$
telle que

- $f$ est continue par morceaux sur $\mathbb{R}$ (ayant au plus un nombre fini de points de discontinuité)
- $f(x) \ge 0$ pour tout $x \in \mathbb{R}$
- $\int_{-\infty}^{+\infty} f(t)\,dt = 1$

## [ch6-s7] Variable aléatoire continue : Densité de probabilité

**Exemple :**

Soit
$$f : \mathbb{R} \to \mathbb{R}, \qquad x \mapsto f(x) := \frac{c}{1 + x^2}.$$
Pour quelle(s) valeur(s) de $c$ la fonction $f$ est-elle bien une densité ?

1. On a $f$ est continue sur $\mathbb{R}$,
2. On a $f$ est positive sur $\mathbb{R}$ pour $c \ge 0$,
3. Calculons l'intégrale $\int_{-\infty}^{+\infty} f(x)\,dx$.
$$\int_{-\infty}^{+\infty} f(x)\,dx = c\int_{-\infty}^{+\infty} \frac{dx}{1 + x^2} = c\left(\lim_{x \to +\infty} \arctan(x) - \lim_{x \to -\infty} \arctan(x)\right) = c\pi.$$

Donc $f$ est une densité de probabilité si $c = \frac{1}{\pi}$.

## [ch6-s8] Loi d'une variable aléatoire continue

**Définition : Loi d'une variable aléatoire continue**

Une application $X : \Omega \to \mathbb{R}$ est appelée variable aléatoire continue (ou de loi continue) s'il existe une fonction de densité $f$ telle que : pour tout $(a, b) \in \mathbb{R}^2$
$$P(a \le X \le b) = \int_a^b f(x)\,dx.$$
La loi de $X$ est définie par la fonction de densité $f$.

## [ch6-s9] Loi d'une variable aléatoire continue

**Proposition :**

La probabilité de trouver $X$ dans un intervalle $[a, b]$ donné apparaît comme l'aire d'une partie du graphique située entre la courbe de la densité $f$ et l'axe des abscisses.

(Figure : aire sous la courbe de $f$ entre $a$ et $b$.)
$$P(a \le X \le b) = \int_a^b f(t)\,dt$$

## [ch6-s10] Loi d'une variable aléatoire continue

**Proposition :**

- $\forall a \in \mathbb{R}$, $P(X = a) = 0$.
- $\forall a, b \in \mathbb{R}$, $P(a \le X \le b) = P(a < X \le b) = P(a \le X < b) = P(a < X < b)$.

## [ch6-s11] Fonction de répartition d'une v.a.c.

**Définition : Fonction de répartition**

On appelle fonction de répartition de la v.a.c. $X$, la fonction
$$F : \mathbb{R} \to [0, 1], \qquad x \mapsto F(x) := P(X \le x) := \int_{-\infty}^{x} f(t)\,dt.$$

(Figure : aire sous la courbe de $f$ à gauche de $x$, égale à $P(X \le x) = \int_{-\infty}^{x} f(t)\,dt$.)

## [ch6-s12] Fonction de répartition d'une v.a.c.

**Propriété :**

1. $F$ est une fonction continue à droite,
2. $F$ est une fonction croissante,
3. $F'(x) = f(x)$,
4. $\lim_{x \to -\infty} F(x) = 0$ et $\lim_{x \to +\infty} F(x) = 1$,
5. $P(a \le X \le b) = \int_a^b f(x)\,dx = F(b) - F(a)$,
6. $P(X > a) = 1 - P(X \le a) = 1 - \int_{-\infty}^{a} f(x)\,dx = 1 - F(a)$.

## [ch6-s13] Fonction de répartition d'une v.a.c.

**Exemple :**

Soit
$$f : \mathbb{R} \to \mathbb{R}, \qquad x \mapsto f(x) := \begin{cases} \cos(x) & \text{si } x \in ]0, \frac{\pi}{2}] \\ 0, & \text{sinon} \end{cases}$$
Déterminer la fonction de répartition $F$.

## [ch6-s14] Fonction de répartition d'une v.a.c.

La fonction de répartition est alors donnée par

- Si $x \in ]-\infty, 0]$, et on a $t \le x \Rightarrow t \in ]-\infty, 0]$, alors $F(x) = \int_{-\infty}^{x} f(t)\,dt = \int_{-\infty}^{x} 0\,dt = 0$.
- Si $x \in ]0, \frac{\pi}{2}]$, et on a $t \le x \Rightarrow t \in ]-\infty, \frac{\pi}{2}]$, alors $F(x) = \int_{-\infty}^{x} f(t)\,dt = \int_{-\infty}^{0} f(t)\,dt + \int_0^x f(t)\,dt = \int_0^x \cos(t)\,dt = \sin(x)$.
- Si $x \in ]\frac{\pi}{2}, +\infty[$, et on a $t \le x \Rightarrow t \in ]-\infty, +\infty[$, alors $F(x) = \int_{-\infty}^{x} f(t)\,dt = \int_{-\infty}^{0} f(t)\,dt + \int_0^{\pi/2} f(t)\,dt + \int_{\pi/2}^{x} f(t)\,dt = 1$.

Alors
$$F(x) = \begin{cases} 0 & \text{si } x < 0 \\ \sin(x) & \text{si } 0 \le x \le \frac{\pi}{2} \\ 1 & \text{si } x \ge \frac{\pi}{2} \end{cases}$$

## [ch6-s15] Paramètres d'une loi continue : Espérance

**Définition : Espérance mathématique**

Soit $X$ une v.a.c. admettant une densité $f$, l'espérance mathématique de la v.a.c. $X$ est le réel,
$$E(X) = \int_{-\infty}^{+\infty} x f(x)\,dx.$$
L'espérance caractérise le comportement moyen de la variable aléatoire.

**Interprétation :**

L'espérance mathématique de $X$ représente :

- la moyenne de $X$ pondérée par les coefficients $f(x_i)$.
- la valeur vers laquelle tend la moyenne d'un grand nombre de réalisations de la variable $X$ répétées de manière indépendante.

## [ch6-s16] Quelques propriétés de l'espérance

**Centralisation**

Une v.a $X$ est dite centrée si et seulement si son espérance est nulle : $E(X) = 0$. Si $X$ admet une espérance alors la v.a $X - E(X)$ est centrée.

**Propriété :**

1. Si $X$ est une variable aléatoire positive (i.e. $P(X \ge 0) = 1$), alors $E(X) \ge 0$,
2. Linéarité : Soient $X$ et $Y$ deux v.a et $a, b \in \mathbb{R}$, alors $E(aX + bY) = aE(X) + bE(Y)$.
3. Inégalité de Cauchy-Schwarz : $[E(X)]^2 \le E(X^2)$.

## [ch6-s17] Paramètres d'une loi continue : Variance

**Définition : Variance**

Soit $X$ une v.a.c. admettant une densité $f$, la variance de la v.a.c. $X$ est le réel positif
$$\operatorname{Var}(X) := E[(X - E(X))^2] = \int_{-\infty}^{+\infty} x^2 f(x)\,dx - \left(\int_{-\infty}^{+\infty} x f(x)\,dx\right)^2 \ge 0$$

Autre expression de $\operatorname{Var}(X)$ :
$$\operatorname{Var}(X) = E(X^2) - E(X)^2$$

On appelle écart-type de la v.a.c. $X$ le réel positif, $\sigma(X) = \sqrt{\operatorname{Var}(X)}$.

## [ch6-s18] Paramètres d'une loi continue : Variance

**Interprétation :**

La variance mathématique de $X$ :

- représente la moyenne des écarts entre $X$ et $E(X)$ au carré.
- mesure la dispersion de la v.a.c. $X$ autour de $E(X)$.

## [ch6-s19] Quelques propriétés de la variance

**Normalisation**

Une v.a $X$ est dite réduite si et seulement si sa variance est égale à 1 : $\operatorname{Var}(X) = 1$.

**Propriété :**

Soient $X$ une v.a et $a, b \in \mathbb{R}$.

1. Si $X$ est une constante alors $\operatorname{Var}(X) = 0$.
2. $\operatorname{Var}(aX + b) = \operatorname{Var}(aX) = a^2 \operatorname{Var}(X)$,
3. $\sigma(aX + b) = |a|\sigma(X)$.

## [ch6-s20] Moments d'ordre k

**Définition :**

On appelle moment d'ordre $k$ ($k \ge 1$) de $X$, l'espérance mathématique de la v.a $X^k$
$$m_k = E(X^k) = \int_{-\infty}^{+\infty} x^k f(x)\,dx$$
On appelle moment centré d'ordre $k$ de $X$ l'expression suivante :
$$\mu_k = E[(X - E(X))^k] = \int_{-\infty}^{+\infty} (x - E(X))^k f(x)\,dx$$

**Remarque :**

- Le moment d'ordre 1 est l'espérance mathématique $m_1 = E(X)$.
- Le moment centré d'ordre 1 est nul $\mu_1 = 0$.
- Le moment centré d'ordre 2 est la variance $\mu_2 = \operatorname{Var}(X)$.

## [ch6-s21] Paramètres d'une loi continue

**Exemple :**

On considère une variable aléatoire réelle de densité donnée par
$$f(x) = \begin{cases} -2x + 2 & \text{si } x \in [0, 1], \\ 0 & \text{sinon} \end{cases}$$

1. La fonction $f$ est-elle bien une densité ?
2. Déterminer la fonction de répartition $F$ de la variable $X$.
3. Calculer $P(X \ge \frac{1}{2})$, $E(X)$, $\operatorname{Var}(X)$.

## [ch6-s22] Paramètres d'une loi continue

1. Montrons que $f$ est une densité
   - La fonction $f$ est continue et positive sur $\mathbb{R}$.
   - La fonction $f$ est intégrable : $\int_{-\infty}^{+\infty} f(x)\,dx = \int_0^1 (-2x + 2)\,dx = 1$.
   - Donc $f$ est une densité de probabilité.
2. La fonction de répartition est donnée par
   - Si $x \in ]-\infty, 0]$, alors $F(x) = \int_{-\infty}^{x} f(t)\,dt = \int_{-\infty}^{x} 0\,dt = 0$.
   - Si $x \in ]0, 1]$, alors $F(x) = \int_{-\infty}^{x} f(t)\,dt = \int_{-\infty}^{0} f(t)\,dt + \int_0^x f(t)\,dt = \int_0^x (-2t + 2)\,dt = -x^2 + 2x$.
   - Si $x \in ]1, +\infty[$, alors $F(x) = \int_{-\infty}^{0} f(t)\,dt + \int_0^1 f(t)\,dt + \int_1^x f(t)\,dt = 1$.

D'où
$$F(x) = \begin{cases} 0 & \text{si } x \le 0 \\ -x^2 + 2x & \text{si } 0 < x \le 1 \\ 1 & \text{si } x \ge 1 \end{cases}$$

## [ch6-s23] Paramètres d'une loi continue

3. Calculons $P(X \ge \frac{1}{2})$ :
$$P\left(X \ge \frac{1}{2}\right) = 1 - F\left(\frac{1}{2}\right) = \frac{1}{2}$$
4. Calculons $E(X)$ :
$$E(X) = \int_{-\infty}^{+\infty} x f(x)\,dx = \int_0^1 x(-2x + 2)\,dx = \frac{1}{3}$$
5. Calculons $\operatorname{Var}(X) = E(X^2) - E(X)^2$ :
$$E(X^2) = \int_{-\infty}^{+\infty} x^2 f(x)\,dx = \int_0^1 x^2(-2x + 2)\,dx = \frac{1}{6}$$
Donc $\operatorname{Var}(X) = E(X^2) - E(X)^2 = \frac{1}{6} - \frac{1}{9}$.

## [ch6-s24] Espérance mathématique du couple

**Définition : Espérance mathématique du couple**

On définit, comme pour les couples discrets, l'espérance d'un couple de variables aléatoires continues comme étant le couple des espérances :
$$E[(X, Y)] = (E(X), E(Y))$$

## [ch6-s25] Covariance - Corrélation

**Définition : Covariance**

Soient $X$ et $Y$ deux variables aléatoires dont les variances sont définies. La covariance de $X$ et $Y$ est le réel,
$$\operatorname{Cov}(X, Y) = E[(X - E(X))(Y - E(Y))] = E(XY) - E(X)E(Y)$$

**Définition : Coefficient de corrélation**

Soient $X$ et $Y$ deux variables aléatoires dont les variances sont définies. On appelle coefficient de corrélation des v.a $X$ et $Y$ le réel compris entre $-1$ et $1$,
$$\rho(X, Y) = \frac{\operatorname{Cov}(X, Y)}{\sigma(X)\sigma(Y)}$$

## [ch6-s26] Matrice de variance-covariance

**Définition : Matrice de variance-covariance**

On appelle matrice de variance-covariance du couple $(X, Y)$ la matrice carrée d'ordre 2 définie par :
$$\Gamma(X, Y) = E\left[(X - E(X), Y - E(Y))\, {}^t(X - E(X), Y - E(Y))\right] = \begin{pmatrix} \operatorname{Var}(X) & \operatorname{Cov}(X, Y) \\ \operatorname{Cov}(X, Y) & \operatorname{Var}(Y) \end{pmatrix}$$

Cette matrice est symétrique et à valeurs propres positives. Ses termes diagonaux sont les variances des composantes du couple.

## [ch6-s27] Quelques propriétés

**Propriété :**

Soient $X$, $Y$, $Z$ des v.a.c. et $a, b \in \mathbb{R}$.

- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) + 2\operatorname{Cov}(X, Y)$.
- $\operatorname{Var}(X - Y) = \operatorname{Var}(X) + \operatorname{Var}(Y) - 2\operatorname{Cov}(X, Y)$.
- $\operatorname{Var}(aX + bY) = a^2\operatorname{Var}(X) + b^2\operatorname{Var}(Y) + 2ab\operatorname{Cov}(X, Y)$.
- $\operatorname{Cov}(aX + bY, Z) = a\operatorname{Cov}(X, Z) + b\operatorname{Cov}(Y, Z)$.

**Proposition :**

Si $X$ et $Y$ sont deux v.a indépendantes, alors on a :

- $E(XY) = E(X)E(Y)$.
- $\operatorname{Var}(X + Y) = \operatorname{Var}(X) + \operatorname{Var}(Y)$.
- $\operatorname{Cov}(X, Y) = 0$.
- $\rho(X, Y) = 0$.

La réciproque est fausse.

## [ch6-s28] Exemple

**Exemple :**

Soit la fonction $f$ définie sur $\mathbb{R}$ par $f(x) = e^x$ si $x < 0$ et 0 sinon.

1. Montrer que $f$ est une densité de probabilité d'une certaine variable aléatoire, que l'on notera $X$.
2. Déterminer la fonction de répartition de $X$.
3. Montrer que $X$ admet une espérance et la calculer.
4. On pose $Y = 2X + 1$. Déterminer la fonction de répartition de $Y$.
5. Démontrer que $Y$ est une variable aléatoire à densité, et déterminer la densité de $Y$.
6. Montrer que $Y$ admet une espérance et la calculer.
7. Calculer $\operatorname{Var}(X, Y)$ et $\operatorname{Cov}(X, Y)$.
8. Reprendre les mêmes questions avec $Y = X^2$.

## [ch6-s29] Exemple

1. La fonction $f$ est positive et continue par morceaux. Elle est donc la densité de probabilité d'une variable aléatoire $X$ si $\lim_{x \to -\infty} \int_x^0 f(t)\,dt = 1$. Mais
$$\int_x^0 e^t\,dt = [e^t]_x^0 = 1 - e^x \to 1$$
lorsque $x \to -\infty$.
2. $X$ est à valeurs dans $]-\infty, 0]$, donc $F_X(t) = 1$ si $t \ge 0$. Pour $t < 0$, on a
$$F_X(t) = \int_{-\infty}^{t} e^x\,dx = e^t.$$
3. La fonction $xf$, qui est nulle sur $[0, +\infty[$ et continue sur $\mathbb{R}$ sauf en zéro, est intégrable au voisinage de $-\infty$ car négligeable devant $1/x^2$ en ce point. Ainsi, $f$ admet une espérance. On calcule cette espérance par une intégration par parties. En effet,
$$E(X) = \int_{-\infty}^{0} x e^x\,dx = [x e^x]_{-\infty}^{0} - \int_{-\infty}^{0} e^x\,dx = -1.$$

## [ch6-s30] Exemple

4.
   - 4.1. Soit $t \in \mathbb{R}$. On a $Y \le t \iff 2X + 1 \le t \iff X \le (t - 1)/2$. Ainsi, $F_Y(t) = F_X((t - 1)/2) = e^{(t-1)/2}$ si $t \le 1$, et $F_Y(t) = 1$ si $t > 1$.
   - 4.2. La fonction de répartition $F_Y$ est dérivable sauf en 1. On en déduit que $Y$ admet une densité donnée, pour $t \neq 1$, par $f(t) = F_Y'(t)$. Ainsi, pour $t < 1$, on a $f(t) = \frac{1}{2}e^{(t-1)/2}$ et pour $t \ge 1$, $f(t) = 0$.
   - 4.3. On reproduit la même démarche. On a
$$Y \le t \iff X^2 \le t.$$
Ainsi, si $t < 0$, on a $F_Y(t) = 0$. Si $t \ge 0$, on a
$$Y \le t \iff -\sqrt{t} \le X \le \sqrt{t} \iff -\sqrt{t} \le X \le 0$$
puisque $X$ est à valeurs dans $\mathbb{R}_-$. On en déduit que
$$F_Y(t) = P(-\sqrt{t} \le X \le 0) = 1 - P(X < -\sqrt{t}) = 1 - F_X(\sqrt{t}) = 1 - e^{-\sqrt{t}}.$$
On détermine la densité de $Y$ en dérivant cette fonction de répartition. Ainsi, $Y$ admet pour densité $f(t) = \frac{1}{2\sqrt{t}}e^{-\sqrt{t}}$ si $t \ge 0$, $f(t) = 0$ sinon.

## [ch6-s31] Lois à densité classiques : Loi uniforme

**Définition (Loi uniforme)**

La v.a. $X$ suit une loi uniforme sur l'intervalle borné $[\alpha, \beta]$ si elle a une densité $f$ constante sur cet intervalle et nulle en dehors. Sa densité est alors,
$$f(x) = \begin{cases} \frac{1}{(\beta - \alpha)} & \text{si } x \in [\alpha, \beta] \\ 0 & \text{sinon} \end{cases}$$
On écrit $X \sim \mathcal{U}([\alpha, \beta])$ et sa fonction de répartition est :
$$F(x) = \begin{cases} 0 & \text{si } x \le \alpha \\ \frac{x - \alpha}{\beta - \alpha} & \text{si } x \in [\alpha, \beta] \\ 1 & \text{si } x \ge \beta \end{cases}$$

## [ch6-s32] Lois à densité classiques : Loi uniforme

(Figure : Courbe de la densité de la loi Uniforme, un créneau constant entre $a$ et $b$, nul ailleurs.)

## [ch6-s33] Lois à densité classiques : Loi uniforme

**Moments**

L'espérance et la variance de $X \sim \mathcal{U}([\alpha, \beta])$ sont :
$$E(X) = \frac{\beta + \alpha}{2} \quad \text{et} \quad V(X) = \frac{(\beta - \alpha)^2}{12}$$

**Domaine d'application**

Cette loi modélise un phénomène uniforme (équipartition) sur un intervalle donné.

## [ch6-s34] Lois à densité classiques : Loi uniforme

**Exemple :**

A partir de 7 heures du matin, les bus passent toutes les quinze minutes à un arrêt précis. Un usager se présente à cet arrêt entre 7h et 7h30. On suppose que l'heure exacte de son arrivée, représentée par le nombre de minutes après 7h, est une variable aléatoire $X$.

1. Déterminer la loi de $X$.
2. Quelle est la probabilité que l'usager attende moins de cinq minutes le prochain bus ?
3. Qu'il l'attende plus de dix minutes ?

## [ch6-s35] Lois à densité classiques : Loi uniforme

1. $X$ est une variable aléatoire uniformément répartie sur l'intervalle $[0, 30]$.
2. L'usager attendra moins de cinq minutes si son heure d'arrivée est comprise entre 7h10 et 7h15, ou entre 7h25 et 7h30. Ceci revient à $X$ appartient à $[10, 15]$ ou $X$ appartient à $[25, 30]$. La probabilité recherchée est donc
$$p = P(10 \le X \le 15) + P(25 \le X \le 30) = F(15) - F(10) + F(30) - F(25) = \frac{15}{30} - \frac{10}{30} + \frac{30}{30} - \frac{25}{30} = \frac{1}{3}$$
3. La probabilité qu'il attende plus de dix minutes revient à déterminer la probabilité de l'heure d'arrivée comprise entre 7h et 7h05 ou entre 7h15 et 7h20. On trouve à nouveau une probabilité de $\frac{1}{3}$.

## [ch6-s36] Lois à densité classiques : Loi exponentielle

**Définition (Loi exponentielle)**

Une v.a $X$ suit la loi exponentielle de paramètre $\lambda > 0$ si elle admet pour densité la fonction :
$$f(x) = \begin{cases} \lambda e^{-\lambda x} & \text{si } x \ge 0 \\ 0 & \text{si } x < 0 \end{cases}$$
et on écrit $X \sim \mathcal{E}(\lambda)$, et sa fonction de répartition est :
$$F(x) = \begin{cases} 1 - e^{-\lambda x} & \text{si } x \ge 0 \\ 0 & \text{si } x < 0 \end{cases}$$

## [ch6-s37] Lois à densité classiques : Loi exponentielle

(Figure : Courbe de la densité de la loi exponentielle.)

## [ch6-s38] Lois à densité classiques : Loi exponentielle

**Moments**

L'espérance et la variance de $X \sim \mathcal{E}(\lambda)$ sont :
$$E(X) = \frac{1}{\lambda} \quad \text{et} \quad V(X) = \frac{1}{\lambda^2}$$

**Domaine d'application**

- Les lois exponentielles sont souvent utilisées pour modéliser des temps d'attente ou des durées de vie.
- Le paramètre $\alpha$ désigne l'inverse du temps d'attente moyen.
- Par exemple, les temps d'attente à partir de maintenant du prochain tremblement de terre, de la prochaine panne d'un appareil, de la prochaine désintégration dans un réacteur nucléaire.

## [ch6-s39] Lois à densité classiques : Loi Gamma

**Définition (Loi Gamma)**

Une v.a $X$ suit la loi Gamma de paramètre $(a, \lambda) \in (\mathbb{R}_+^*)^2$ si elle admet pour densité la fonction :
$$f(x) = \begin{cases} \frac{\lambda^a}{\Gamma(a)} x^{a-1} e^{-\lambda x} & \text{si } x > 0, \\ 0 & \text{si } x \le 0 \end{cases}$$
avec $\Gamma(a) = \int_0^{+\infty} x^{a-1} e^{-\lambda x}\,dx$ et on écrit $X \sim \Gamma(a, \lambda)$.

**Propriété : de la fonction $\Gamma$**

- $\Gamma(1) = 1$.
- $\Gamma(1/2) = \sqrt{\pi}$.
- $\Gamma(x) = (x - 1)\Gamma(x - 1)$ pour $x > 1$.
- Si $x = n \in \mathbb{N}^*$ alors $\Gamma(n) = (n - 1)!$.

## [ch6-s40] Lois à densité classiques : Loi Gamma

**Moments**

L'espérance et la variance de $X \sim \Gamma(a, \lambda)$ sont :
$$E(X) = \frac{a}{\lambda} \quad \text{et} \quad V(X) = \frac{a}{\lambda^2}.$$

Lorsque $a = 1$, on constate que la loi $\Gamma(1, \lambda)$ est la loi exponentielle de paramètre $\lambda$, $\mathcal{E}(\lambda)$.

## [ch6-s41] Lois à densité classiques : Loi Gamma

**Proposition :**

- La somme de $n$ v.a. indépendantes suivant la loi exponentielle $\mathcal{E}(\lambda)$ suit la loi Gamma $\Gamma(n, \lambda)$.
- La somme de deux v.a. indépendantes suivant les lois Gamma $\Gamma(a, \lambda)$ et $\Gamma(b, \lambda)$ suit la loi Gamma $\Gamma(a + b, \lambda)$.

## [ch6-s42] Lois à densité classiques : Loi Normale

**Définition (Loi Normale)**

La v.a $X$ suit la loi normale (ou loi de Gauss) d'espérance mathématique $m$ et de variance $\sigma^2$, si $X$ à valeurs dans $X(\Omega) = \mathbb{R}$ tout entier, est définie à partir de la densité
$$f(x) = \frac{1}{\sqrt{2\pi}\sigma} \exp\left(-\frac{(x - m)^2}{2\sigma^2}\right)$$
et on écrit $X \sim \mathcal{N}(m, \sigma^2)$.

Il n'existe par contre pas d'expression simple de sa fonction de répartition autre que la formule intégrale
$$\forall x \in \mathbb{R}, \quad F(x) = \int_{-\infty}^{x} f(t)\,dt$$

## [ch6-s43] Lois à densité classiques : Loi Normale

(Figure : Courbe de la densité de la loi normale.)

**Moments**

L'espérance et la variance de $X \sim \mathcal{N}(m, \sigma^2)$ sont :
$$E(X) = m \quad \text{et} \quad V(X) = \sigma^2.$$

## [ch6-s44] Lois à densité classiques : Loi Normale

**Proposition :**

Soit $X \sim \mathcal{N}(m, \sigma^2)$. Lorsque $m = 0$ et $\sigma^2 = 1$ on l'appelle la loi normale standard ou loi normale centrée réduite $X \sim \mathcal{N}(0, 1)$. La densité de $X$ est donnée par :
$$\varphi(t) = \frac{1}{\sqrt{2\pi}} \exp\left(-\frac{t^2}{2}\right), \quad \forall t \in \mathbb{R}$$
et sa fonction de répartition $\Phi$ est donnée par la formule :
$$\Phi(x) = \frac{1}{\sqrt{2\pi}} \int_{-\infty}^{x} \exp\left(-\frac{t^2}{2}\right) dt, \quad \forall x \in \mathbb{R}.$$
et on a l'identité : $\Phi(-x) = 1 - \Phi(x)$, $\forall x \in \mathbb{R}$.

La table suivante donne pour tout $x$ de 0 jusqu'à 2.99 par pas de 0.01, la valeur de $\Phi(x)$. L'entrée en ligne donne les deux premiers chiffres de $x$.

## [ch6-s45] Lois à densité classiques : Loi Normale

Table de la fonction de répartition $\Phi(x)$ de $\mathcal{N}(0, 1)$ (ligne : unités et dixièmes de $x$ ; colonne : centièmes).

| $x$ | 0.00 | 0.01 | 0.02 | 0.03 | 0.04 | 0.05 | 0.06 | 0.07 | 0.08 | 0.09 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0,0 | 0.50000 | 0.50399 | 0.50798 | 0.51197 | 0.51595 | 0.51994 | 0.52392 | 0.52790 | 0.53188 | 0.53586 |
| 0,1 | 0.53983 | 0.54380 | 0.54776 | 0.55172 | 0.55567 | 0.55962 | 0.56356 | 0.56749 | 0.57142 | 0.57535 |
| 0,2 | 0.57926 | 0.58317 | 0.58706 | 0.59095 | 0.59483 | 0.59871 | 0.60257 | 0.60642 | 0.61026 | 0.61409 |
| 0,3 | 0.61791 | 0.62172 | 0.62552 | 0.62930 | 0.63307 | 0.63683 | 0.64058 | 0.64431 | 0.64803 | 0.65173 |
| 0,4 | 0.65542 | 0.65910 | 0.66276 | 0.66640 | 0.67003 | 0.67364 | 0.67724 | 0.68082 | 0.68439 | 0.68793 |
| 0,5 | 0.69146 | 0.69497 | 0.69847 | 0.70194 | 0.70540 | 0.70884 | 0.71226 | 0.71566 | 0.71904 | 0.72240 |
| 0,6 | 0.72575 | 0.72907 | 0.73237 | 0.73565 | 0.73891 | 0.74215 | 0.74537 | 0.74857 | 0.75175 | 0.75490 |
| 0,7 | 0.75804 | 0.76115 | 0.76424 | 0.76730 | 0.77035 | 0.77337 | 0.77637 | 0.77935 | 0.78230 | 0.78524 |
| 0,8 | 0.78814 | 0.79103 | 0.79389 | 0.79673 | 0.79955 | 0.80234 | 0.80511 | 0.80785 | 0.81057 | 0.81327 |
| 0,9 | 0.81594 | 0.81859 | 0.82121 | 0.82381 | 0.82639 | 0.82894 | 0.83147 | 0.83398 | 0.83646 | 0.83891 |
| 1,0 | 0.84134 | 0.84375 | 0.84614 | 0.84849 | 0.85083 | 0.85314 | 0.85543 | 0.85769 | 0.85993 | 0.86214 |
| 1,1 | 0.86433 | 0.86650 | 0.86864 | 0.87076 | 0.87286 | 0.87493 | 0.87698 | 0.87900 | 0.88100 | 0.88298 |
| 1,2 | 0.88493 | 0.88686 | 0.88877 | 0.89065 | 0.89251 | 0.89435 | 0.89617 | 0.89796 | 0.89973 | 0.90147 |
| 1,3 | 0.90320 | 0.90490 | 0.90658 | 0.90824 | 0.90988 | 0.91149 | 0.91309 | 0.91466 | 0.91621 | 0.91774 |
| 1,4 | 0.91924 | 0.92073 | 0.92220 | 0.92364 | 0.92507 | 0.92647 | 0.92785 | 0.92922 | 0.93056 | 0.93189 |
| 1,5 | 0.93319 | 0.93448 | 0.93574 | 0.93699 | 0.93822 | 0.93943 | 0.94062 | 0.94179 | 0.94295 | 0.94408 |
| 1,6 | 0.94520 | 0.94630 | 0.94738 | 0.94845 | 0.94950 | 0.95053 | 0.95154 | 0.95254 | 0.95352 | 0.95449 |
| 1,7 | 0.95543 | 0.95637 | 0.95728 | 0.95818 | 0.95907 | 0.95994 | 0.96080 | 0.96164 | 0.96246 | 0.96327 |
| 1,8 | 0.96407 | 0.96485 | 0.96562 | 0.96638 | 0.96712 | 0.96784 | 0.96856 | 0.96926 | 0.96995 | 0.97062 |
| 1,9 | 0.97128 | 0.97193 | 0.97257 | 0.97320 | 0.97381 | 0.97441 | 0.97500 | 0.97558 | 0.97615 | 0.97670 |
| 2,0 | 0.97725 | 0.97778 | 0.97831 | 0.97882 | 0.97932 | 0.97982 | 0.98030 | 0.98077 | 0.98124 | 0.98169 |
| 2,1 | 0.98214 | 0.98257 | 0.98300 | 0.98341 | 0.98382 | 0.98422 | 0.98461 | 0.98500 | 0.98537 | 0.98574 |
| 2,2 | 0.98610 | 0.98645 | 0.98679 | 0.98713 | 0.98745 | 0.98778 | 0.98809 | 0.98840 | 0.98870 | 0.98899 |
| 2,3 | 0.98928 | 0.98956 | 0.98983 | 0.99010 | 0.99036 | 0.99061 | 0.99086 | 0.99111 | 0.99134 | 0.99158 |
| 2,4 | 0.99180 | 0.99202 | 0.99224 | 0.99245 | 0.99266 | 0.99286 | 0.99305 | 0.99324 | 0.99343 | 0.99361 |
| 2,5 | 0.99379 | 0.99396 | 0.99413 | 0.99430 | 0.99446 | 0.99461 | 0.99477 | 0.99492 | 0.99506 | 0.99520 |
| 2,6 | 0.99534 | 0.99547 | 0.99560 | 0.99573 | 0.99585 | 0.99598 | 0.99609 | 0.99621 | 0.99632 | 0.99643 |
| 2,7 | 0.99653 | 0.99664 | 0.99674 | 0.99683 | 0.99693 | 0.99702 | 0.99711 | 0.99720 | 0.99728 | 0.99736 |
| 2,8 | 0.99744 | 0.99752 | 0.99760 | 0.99767 | 0.99774 | 0.99781 | 0.99788 | 0.99795 | 0.99801 | 0.99807 |
| 2,9 | 0.99813 | 0.99819 | 0.99825 | 0.99831 | 0.99836 | 0.99841 | 0.99846 | 0.99851 | 0.99856 | 0.99861 |

## [ch6-s46] Lois à densité classiques : Loi Normale

Et pour les grandes valeurs de $x$ :

| $x$ | 3,0 | 3,1 | 3,2 | 3,3 | 3,4 | 3,5 | 3,6 | 3,8 | 4,0 | 4,5 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| $\Phi(x)$ | 0.99865 | 0.99903 | 0.99931 | 0.99952 | 0.99966 | 0.99977 | 0.99984 | 0.99993 | 0.99996 | 0.99999 |

**Exemple :**

- $\Phi(1{,}73) = P(X \le 1{,}73) = 0.95818$,
- $\Phi(1{,}96) = P(X \le 1{,}96) = 0.975$,
- $\Phi(-1{,}54) = 1 - \Phi(1{,}54) = 1 - 0.93822 = 0.06178$.

## [ch6-s47] Lois à densité classiques : Loi Normale

**Propriété :**

Soient $X \sim \mathcal{N}(m, \sigma^2)$ et $a, b \in \mathbb{R}$ alors on a :

- $Y = aX + b \sim \mathcal{N}(am + b, a^2\sigma^2)$.
- Si $X \sim \mathcal{N}(m, \sigma^2)$ alors $Z = \frac{X - m}{\sigma} \sim \mathcal{N}(0, 1)$.
- Si $Z \sim \mathcal{N}(0, 1)$ alors $X = \sigma Z + m \sim \mathcal{N}(m, \sigma^2)$.

## [ch6-s48] Lois à densité classiques : Loi Normale

**Exemple :**

Considérons $X$ une v.a. qui suit une loi $\mathcal{N}(6, 2)$. Et soit $Z$ une v.a. de loi $\mathcal{N}(0, 1)$, on a par exemple :
$$P(X \le 7) = P\left(\frac{X - 6}{2} \le \frac{7 - 6}{2}\right) = P\left(Z \le \frac{1}{2}\right) = 0.6915$$

## [ch6-s49] Lois à densité classiques : Loi Normale - Manipulation de la loi normale

(Figure : Allure de la densité en fonction de $m$ et $\sigma$ : courbes pour $\mu = 0, \sigma^2 = 0.2$ ; $\mu = 0, \sigma^2 = 1.0$ ; $\mu = 0, \sigma^2 = 5.0$ ; $\mu = -2, \sigma^2 = 0.5$.)

## [ch6-s50] Lois à densité classiques : Loi Normale - Manipulation de la loi normale

(Figure : Concentration autour de la moyenne : environ 68% des individus sont compris dans l'intervalle $m \pm 1\sigma$, environ 95% dans $m \pm 2\sigma$, environ 99,8% dans $m \pm 3\sigma$.)

Autrement dit, lorsque l'on a une variable aléatoire qui suit une loi normale $X \sim \mathcal{N}(m, \sigma^2)$, on est "pratiquement sûr" que la valeur se situera entre $m - 3\sigma$ et $m + 3\sigma$.

## [ch6-s51] Lois à densité classiques : Loi Normale

**Proposition :**

La somme de deux v.a. indépendantes suivant les lois Normales $\mathcal{N}(m_1, \sigma_1^2)$ et $\mathcal{N}(m_2, \sigma_2^2)$ suit la loi Normale $\mathcal{N}(m_1 + m_2, \sigma_1^2 + \sigma_2^2)$.

## [ch6-s52] Lois à densité classiques : Loi Normale

**Domaine d'application**

Cette loi joue un rôle fondamental en statistique et elle apparaît comme loi limite de certaines caractéristiques d'échantillons de grandes tailles. Son domaine d'application est varié : apprentissage automatique, médecine, ... La loi normale est apparue naturellement (d'où son nom) comme limite de certains processus. C'est la loi la plus connue des probabilités, parfois sous le vocable loi de Laplace-Gauss et caractérisée par une célèbre "courbe en cloche".

## [ch6-s53] Lois à densité classiques : Loi khi-deux

**Définition (Loi khi-deux)**

Soient $X_1, X_2, \dots, X_n$ $n$ v.a indépendantes de même loi normale standard $\mathcal{N}(0, 1)$. La v.a $X$ définie par
$$X = X_1^2 + X_2^2 + \dots + X_n^2$$
suit la loi de khi-deux à $n$ degrés de liberté, sa densité de probabilité est définie par :
$$f_n(x) = \begin{cases} \frac{1}{2^{\frac{n}{2}}\Gamma(\frac{n}{2})} x^{\frac{n}{2} - 1} \exp\left[-\frac{n}{2}\right] & \text{si } x \ge 0 \\ 0 & \text{si } x < 0 \end{cases}$$
Avec $\Gamma(a) = \int_0^{+\infty} x^{a-1} e^{-\lambda x}\,dx$ et on écrit $X \sim \chi^2(n)$.

## [ch6-s54] Lois à densité classiques : Loi khi-deux

(Figure : Courbe de la densité de la loi $\chi^2(n)$.)

## [ch6-s55] Lois à densité classiques : Loi khi-deux

**Moments**

L'espérance et la variance de $X \sim \mathcal{N}(m, \sigma^2)$ sont :
$$E(X) = n \quad \text{et} \quad \operatorname{Var}(X) = 2n.$$

**Proposition :**

- Soit $X$ v.a. qui suit la loi de khi-deux à $n$ degrés de liberté, $X \ge 0$ ; cette loi n'est donc pas symétrique.
- La loi de probabilité de khi-deux est une loi Gamma de paramètres $a = \frac{n}{2}$ et $\lambda = \frac{1}{2}$, $\Gamma(\frac{n}{2}, \frac{1}{2})$.

## [ch6-s56] Lois à densité classiques : Loi de Student

**Définition (Loi de Student)**

Soient $X_1$ une v.a normale standard ($X_1 \sim \mathcal{N}(0, 1)$) et $X_2$ une v.a indépendante de $X_1$ ayant la loi de khi-deux à $n$ degrés de liberté ($X_2 \sim \chi^2(n)$). La v.a $T$ définie par
$$X = \frac{X_1}{\sqrt{\frac{X_2}{n}}}$$
suit la loi de Student à $n$ degrés de liberté ; sa densité de probabilité est définie par :
$$f(x) = \frac{1}{\sqrt{n\pi}} \frac{\Gamma(\frac{n+1}{2})}{\Gamma(\frac{n}{2})} \left(1 + \frac{x^2}{n}\right)^{-\frac{n+1}{2}}, \quad x \in \mathbb{R}.$$
Et on écrit $X \sim \mathcal{T}(n)$.

## [ch6-s57] Lois à densité classiques : Loi de Student

(Figure : Courbe de la densité de la loi Student.)

## [ch6-s58] Lois à densité classiques : Loi de Student

**Moments**

L'espérance et la variance de $X_2 \sim \chi^2(n)$ sont :
$$E(X) = 0 \quad \text{et} \quad \operatorname{Var}(X) = \frac{n}{n - 2}.$$

**Proposition :**

- Soit $X$ v.a. qui suit la loi de Student, $X$ est symétrique.
- Plus $n$ est grand et plus sa distribution se confond avec celle de la loi normale standard.

## [ch6-s59] Convergence en probabilité

Soit $(X_n)$ une suite de variables aléatoires ; c'est une convergence liée aux probabilités.

**Définition (Convergence en probabilité)**

On dit que la suite $(X_n)$ converge en probabilité vers une constante $a$, qu'on note $X_n \xrightarrow{p} a$, si :
$$\forall \epsilon > 0, \quad \lim_{n \to +\infty} P(|X_n - a| \ge \epsilon) = 0$$

## [ch6-s60] Convergence en probabilité

Ou encore :
$$\forall \epsilon > 0, \forall \eta > 0, \exists n_0 > 0 \text{ tel que } n > n_0 \implies P(|X_n - a| \ge \epsilon) < \eta$$

On dit aussi que la suite $(X_n)$ converge en probabilité vers une variable aléatoire $X$, qu'on note : $X_n \xrightarrow{p} X$, si et seulement si la variable aléatoire $X_n - X$ converge vers la constante 0 :
$$X_n \xrightarrow{p} X \iff X_n - X \xrightarrow{p} 0.$$

## [ch6-s61] Convergence en loi

C'est une convergence liée aux fonctions de répartition des variables concernées.

**Définition (Convergence en loi)**

On dit que la suite $(X_n)$ de v.a., de fonctions de répartition $F_n$, converge en loi vers une variable aléatoire $X$, de fonction de répartition $F$, on note $X_n \xrightarrow{\mathcal{L}} X$, si :
$$\lim_{n \to +\infty} F_n(x) = F(x)$$
pour tout point $x$ de continuité de $F$.

## [ch6-s62] Convergence presque sûre

C'est une convergence liée aux variables concernées.

**Définition (Convergence presque sûre)**

On dit que la suite $(X_n)$ de v.a. converge presque sûrement vers une variable $X$, on note $X_n \xrightarrow{p.s} X$, si :
$$P\left(\lim_{n \to +\infty} X_n = X\right) = 1$$
ce qui revient à dire :
$$P\left(\lim_{n \to +\infty} X_n \neq X\right) = 0$$

## [ch6-s63] Convergences

**Remarque :**

On dit que deux variables $X$ et $Y$ sont équivalentes si : $P(X \neq Y) = 0$.

**Proposition :**

On a : convergence p.s $\Rightarrow$ convergence en probabilité $\Rightarrow$ convergence en loi.

## [ch6-s64] Exemple

Soit $n$ un entier naturel non nul et soit $a$ un réel. On considère la fonction $f_n$ définie sur $\mathbb{R}$ par
$$f_n(x) = \frac{an}{\pi(1 + n^2x^2)}.$$

1. Déterminer $a$ pour que $f_n$ soit une densité de variable aléatoire.

Soit $(X_n)$ une suite de variables aléatoires telle que chaque $X_n$ admet pour densité $f_n$.

2. Etudier la convergence en loi de la suite $(X_n)$.
3. Etudier la convergence en probabilité de la suite $(X_n)$.

## [ch6-s65] Exemple

Il faut et il suffit qu'une intégrale soit égale à 1.

1. $f_n$ étant continue et positive, elle sera une densité de variable aléatoire si et seulement si
$$\int_{-\infty}^{+\infty} f_n(x)\,dx = 1.$$
Or,
$$\int_{-\infty}^{+\infty} \frac{an}{\pi(1 + n^2x^2)}\,dx = \frac{a}{\pi}[\arctan(nx)]_{-\infty}^{+\infty} = \frac{a}{\pi} \times \pi = a.$$
$f_n$ est donc une densité de variable aléatoire si et seulement si $a = 1$.

## [ch6-s66] Exemple

2. On a $x f_n(x) \sim_{+\infty} \frac{1}{\pi n x}$ donc l'intégrale est divergente au voisinage de $+\infty$, et c'est une fonction positive. Ainsi, la variable aléatoire $X_n$ n'admet pas d'espérance, ni aucun autre moment.
3. On va prouver que $(X_n)$ converge en probabilité vers 0. Pour cela, on revient à la définition et on fixe $\epsilon > 0$. On doit prouver que $\lim_n P(|X_n| \ge \epsilon) = 0$. Utilisons la densité pour calculer cette probabilité. Puisque la densité est une fonction paire, il faut en réalité démontrer que
$$\int_{\epsilon}^{+\infty} \frac{n}{\pi(1 + n^2x^2)}\,dx \to 0.$$
Faisant le changement de variables $u = nx$, on a
$$\int_{\epsilon}^{+\infty} \frac{n}{\pi(1 + n^2x^2)}\,dx = \int_{n\epsilon}^{+\infty} \frac{du}{\pi(1 + u^2)}.$$
Ceci tend bien vers 0 lorsque $n$ tend vers $+\infty$ car c'est le reste d'une intégrale impropre convergente.

## [ch6-s67] Introduction

Sur un plan plus général, les lois de probabilités mentionnées dans ce chapitre satisfont à un ensemble de convergences, essentielles pour les applications en statistique, et qui s'énoncent comme suit :

## [ch6-s68] Binomiale

- La loi Binomiale $\mathcal{B}(n, p)$ converge, pour $n$ assez grand, et $p$ faible (ou voisin de 1) vers la loi de Poisson de paramètre $\lambda = n.p$.
- Au plan pratique, on peut citer, entre autres, la condition $n \ge 30$ et $p \le 0{,}1$ et $n.p < 15$.

## [ch6-s69] Poisson

- La loi de Poisson de paramètre $\lambda$ converge, pour $n$ assez grand, vers la loi normale $\mathcal{N}(m = \lambda, \sigma^2 = \lambda)$.
- Au plan pratique, la convergence en question devient satisfaisante dès que $\lambda > 15$.

## [ch6-s70] Student

- La loi de Student, $T(n)$, converge, pour $n$ assez grand, vers la loi normale centrée réduite $\mathcal{N}(0, 1)$.
- Au plan pratique, cette approximation devient satisfaisante dès que $n \ge 30$.

## [ch6-s71] Khi-deux

- La loi de Khi-deux, $\chi^2(n)$, converge, pour $n$ assez grand, vers la loi normale $\mathcal{N}(0, 1)$.
- Ici encore, cette approximation est vérifiée à partir de $n = 30$.
