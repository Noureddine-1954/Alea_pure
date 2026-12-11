# Chapitre 5 : Lois discrètes classiques

## [ch5-s1] Cours de Probabilités

**Chapitre 5 : Lois discrètes classiques**

Pr. Imane EL MALKI, Ecole Nationale des Sciences Appliquées de Khouribga.

## [ch5-s2] Plan du chapitre

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s3] Loi uniforme

**Définition (Loi uniforme)**

La v.a $X$ suit la loi uniforme sur $S = \{x_1, \dots, x_n\}$ si :

- $X(\Omega) = S$.
- $P(\{X = x_k\}) = \frac{1}{n} = \frac{1}{\operatorname{Card}(S)}$, $\forall k = 1, \dots, n$.

On écrira : $X \sim \mathcal{U}_{\{x_1, \dots, x_n\}}$.

On a alors
$$E(X) = \frac{1}{n}\sum_{i=1}^{n} x_i \quad \text{et} \quad V(X) = \frac{1}{n}\sum_{i=1}^{n} x_i^2 - [E(X)]^2$$

## [ch5-s4] Loi uniforme

**Exemple :**

On jette un dé bien équilibré, on considère la v.a.d $X$ définie par $X$ = le point marqué par le dé. Déterminer la loi de probabilité de $X$.

$\Omega = \{1, \dots, 6\}$, $X(\Omega) = \{1, \dots, 6\} = S$, si $k \in S$,
$$P(\{k\}) = P(X = k) = \frac{1}{6} = \frac{1}{\operatorname{Card}(S)}$$

## [ch5-s5] Plan : Loi Bernoulli

(Rappel du plan, section 2 : Loi Bernoulli.)

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s6] Loi Bernoulli

Soit une expérience à deux issues, succès et échec (ou vrai et faux) par exemple. Soit la v.a $X$ :
$$\begin{cases} X = 0 & \text{si le résultat est un échec} \\ X = 1 & \text{si le résultat est un succès} \end{cases}$$

La loi de probabilité de la v.a $X$ est : $P(X = 1) = p$ et $P(X = 0) = 1 - p$, ($0 < p < 1$). Avec $p$ la probabilité du succès.

## [ch5-s7] Loi Bernoulli

**Définition (Loi Bernoulli)**

$X$ est une v.a qui suit une loi de Bernoulli de paramètre $p$ ($0 \le p \le 1$) si :

1. $X(\Omega) = \{0, 1\}$.
2. $P(\{1\}) = P(X = 1) = p$, $P(\{0\}) = P(X = 0) = 1 - p$.

On écrira : $X \sim \mathcal{B}er(p)$.

L'espérance et la variance de $X$ sont :
$$E(X) = p, \qquad V(X) = p(1 - p)$$

## [ch5-s8] Loi Bernoulli

**Exemple**

On jette une fois une pièce de monnaie dont la probabilité d'avoir pile est $p$ ($0 \le p \le 1$), on considère la v.a $X$ définie par :
$$X(\omega) = \begin{cases} 1, & \text{si la pièce fait pile ;} \\ 0, & \text{sinon.} \end{cases}$$

Déterminer la loi de probabilité de $X$. Comme $\Omega = \{P, F\}$, $P$ : pile, $F$ : face. Si $\omega \in \{P, F\}$ alors
$$P(\{\omega\}) = \begin{cases} P(X = 1) = p, & \text{si } \omega = P ; \\ P(X = 0) = 1 - p, & \text{si } \omega = F. \end{cases}$$

## [ch5-s9] Plan : Loi Binomiale

(Rappel du plan, section 3 : Loi Binomiale.)

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s10] Loi Binomiale

Soit une expérience à deux issues, succès ou échec (ou vrai et faux) par exemple, on répète cette expérience dans les mêmes conditions $n$ fois. On note $X_k$ la $k$ème observation
$$X_k = \begin{cases} 0 & \text{si le résultat est un échec} \\ 1 & \text{si le résultat est un succès} \end{cases}$$
et $p$ la probabilité du succès.

Les v.a $X_1, \dots, X_n$ sont des v.a de Bernoulli de paramètre $p$ indépendantes.

## [ch5-s11] Loi Binomiale

**Définition (Loi Binomiale)**

On dit qu'une v.a.d $X$ suit une loi Binomiale de paramètres $n$, $p$ ($0 \le p \le 1$) si :

- $X(\Omega) = S = \{0, 1, \dots, n\}$.
- $\forall k \in S$, $P_X(\{k\}) = P(X = k) = C_n^k p^k (1 - p)^{n-k}$.

On note : $X \sim \mathcal{B}(n, p)$.

L'espérance et la variance de $X$ sont :
$$E(X) = \sum_{k=1}^{n} E(X_k) = \sum_{k=1}^{n} E(X_1) = np$$
$$V(X) = \sum_{k=1}^{n} V(X_k) = \sum_{k=1}^{n} V(X_1) = np(1 - p)$$
car $X_1, \dots, X_n$ sont indépendantes.

## [ch5-s12] Loi Binomiale

**Propriétés :**

Soient $X_1$ et $X_2$ deux v.a indépendantes suivant respectivement les lois binomiales $\mathcal{B}(n_1, p)$ et $\mathcal{B}(n_2, p)$, alors $X_1 + X_2$ suit la loi binomiale $\mathcal{B}(n_1 + n_2, p)$.

## [ch5-s13] Loi Binomiale

**Exemple :**

On lance un dé dont les faces sont numérotées de 1 à 6. On appelle événement $E$ l'obtention sur la face supérieure de 3 ou 6. On lance le dé, quelle est la probabilité de l'événement $E$ ? On lance le dé 8100 fois, calculer la moyenne et l'écart-type du nombre d'arrivées de l'événement $E$.

## [ch5-s14] Loi Binomiale

- $P(E) = 1/3$.

On considère l'épreuve à deux issues :

- "succès" si $E$ se produit c'est à dire on obtient 3 ou 6. $p = 1/3$.
- "échec" si $E$ ne se produit pas c'est à dire on n'obtient ni 3 ni 6.

On répète l'épreuve 8100 fois. Soit la v.a $X$ = "nombre d'arrivées de $E$ ou nombre de succès ou nombre d'apparitions de 3 et 6".

$X$ suit la loi binomiale $\mathcal{B}(8100, 1/3)$. Pour $k = 0, 1, 2, \dots, 8100$, $P(X = k) = C_n^k (1/3)^k (2/3)^{n-k}$, $E(X) = 8100 \times \frac{1}{3} = 2700$, $V(X) = 8100 \times \frac{1}{3} \times \frac{2}{3} = 1800$ et $\sigma(X) = \sqrt{1800} = 30\sqrt{2}$.

## [ch5-s15] Loi Binomiale

**Exemple :**

- On jette une pièce de monnaie $n$ fois dans les mêmes conditions.
- La probabilité d'avoir pile est $p$ ($0 \le p \le 1$).
- On considère la v.a.d $X$ égale au nombre de piles lors des $n$ jets.

$$\Omega = \{(\omega_1, \dots, \omega_n) / \omega_i \in \{\pi, F\},\ i = 1, \dots, n\}$$
$$P(\{\omega_i\}) = \begin{cases} p, & \text{si } \omega_i = \pi \\ 1 - p, & \text{si } \omega_i = F \end{cases} \quad i = 1, \dots, n ;$$
et $P(\{\omega\}) = p^k (1 - p)^{n-k}$ où $k$ est le nombre de piles, $k = 0, 1, \dots, n$.

$X(\Omega) = S = \{0, 1, \dots, n\}$, $\mathcal{B} = \mathcal{P}(S)$. Si $k \in S$, $P_X(\{k\}) = P(X = k)$.

## [ch5-s16] Loi Binomiale

Considérons l'événement $(X = k)$ ; s'il est réalisé, on a donc $k$ piles et $(n - k)$ faces. Les $k$ piles ont été obtenus lors des jets numéros $n_1, \dots, n_k$.

Soit $B_{n_1, \dots, n_k}$ = {les jets de rangs $n_1, \dots, n_k$ font piles et les autres font faces}. Or
$$B_{n_1, \dots, n_k} = A_{n_1} \cap \dots \cap A_{n_k} \cap A_{n_{k+1}}^c \cap \dots \cap A_{n_n}^c$$
où $A_{n_j}$ = {le $j$ième jet fait pile}.

Les événements $A_{n_j}$ sont indépendants, donc
$$P(A_{n_1}) \cdots P(A_{n_k}) P(A_{n_{k+1}}^c) \cdots P(A_{n_n}^c) = p^k (1 - p)^{n-k}.$$

## [ch5-s17] Loi Binomiale

**Remarque**

Si $A_1, \dots, A_n$ sont des événements indépendants tels que $P(A_k) = p$ pour tout $k$, alors les indicatrices $\mathbb{1}_{A_k}$ sont des variables de Bernoulli de paramètre $p$. Ainsi,
$$X = \sum_{k=1}^{n} \mathbb{1}_{A_k} \sim \mathcal{B}(n, p).$$

Autrement dit, la somme de $n$ variables de Bernoulli indépendantes de même paramètre $p$ suit une loi binomiale de paramètres $n$ et $p$.

## [ch5-s18] Plan : Loi de poisson

(Rappel du plan, section 4 : Loi de poisson.)

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s19] Loi de poisson

**Définition : Loi de poisson**

On dit que la v.a $X$ suit la loi de poisson de paramètre $\lambda > 0$ si :

- $X(\Omega) = \mathbb{N}$.
- $P(X = k) = \dfrac{\lambda^k \exp[-\lambda]}{k!}$, $\forall k \in \mathbb{N}$.

On note $X \sim \mathcal{P}(\lambda)$.

L'espérance et la variance de $X$ sont :
$$E(X) = \sum_{k=0}^{+\infty} k P(X = k) = \sum_{k=0}^{+\infty} k \frac{\lambda^k \exp[-\lambda]}{k!} = \lambda \quad \text{car} \quad \sum_{k=0}^{+\infty} \frac{\lambda^k}{k!} = \exp[\lambda]$$
$$V(X) = \lambda$$

## [ch5-s20] Loi de poisson

**Propriété :**

Soient $X_1$ et $X_2$ deux v.a indépendantes suivant respectivement les lois de poisson $\mathcal{P}(\lambda_1)$ et $\mathcal{P}(\lambda_2)$, alors $X_1 + X_2$ suit la loi de poisson $\mathcal{P}(\lambda_1 + \lambda_2)$.

**Remarque :**

On utilise la loi de Poisson pour modéliser le nombre d'événements qui se produisent pendant une durée ou dans une zone fixée, lorsque ces événements surviennent de façon aléatoire et à un rythme moyen stable.

Exemples :

- le nombre d'appels reçus par un standard en une heure ;
- le nombre de défauts sur une longueur de tissu ;
- le nombre de clients qui arrivent pendant dix minutes.

## [ch5-s21] Loi de poisson

**Exemple :**

Une machine utilisée dans une chaîne de production tombe en panne en moyenne 2 fois par mois. Soit $X$ le nombre de pannes par mois. Quelle est la probabilité que dans un mois donné la machine ne tombe pas en panne ? tombe en panne au moins deux fois ?

$X$ suit la loi de poisson de paramètre $\lambda = 2$, $X \approx \mathcal{P}(2)$, $P(X = k) = \dfrac{2^k \exp[-2]}{k!}$.

- La machine ne tombe pas en panne donc $k = 0$ et la probabilité est :
$$P(X = 0) = \frac{2^0 \exp[-2]}{0!} = \exp[-2] = 0.135$$
- La machine tombe en panne au moins deux fois donc $k \ge 2$ et la probabilité est :
$$P(X \ge 2) = 1 - P(X < 2) = 1 - (P(X = 0) + P(X = 1)) = 1 - \left(\frac{2^0 e^{-2}}{0!} + \frac{2^1 e^{-2}}{1!}\right) = 1 - (e^{-2} + 2 \times e^{-2}) = 1 - 0.405 = 0.595$$

## [ch5-s22] Approximation de la loi binomiale par la loi de Poisson

**Théorème :**

Soient $X_1, \dots, X_n$ des variables de Bernoulli indépendantes, de même paramètre $p_n$. Alors
$$S_n = X_1 + \dots + X_n \sim \mathcal{B}(n, p_n).$$
Si $n \to +\infty$, $p_n \to 0$ et $np_n \to \lambda > 0$, alors, pour tout entier fixé $k \ge 0$,
$$\lim_{n \to +\infty} P(S_n = k) = \frac{\lambda^k e^{-\lambda}}{k!}.$$
Autrement dit, $S_n$ converge en loi vers une variable de loi de Poisson de paramètre $\lambda$.

En pratique, lorsque $n$ est grand et $p$ petit, on peut approximer $\mathcal{B}(n, p)$ par $\mathcal{P}(\lambda)$, avec $\lambda = np$. Une règle pratique consiste à utiliser cette approximation si
$$n > 30, \qquad p \le 0{,}1, \qquad np < 15.$$
Ces seuils sont indicatifs : l'approximation est d'autant meilleure que $n$ est grand et $p$ est petit.

## [ch5-s23] Approximation de la loi binomiale par la loi de Poisson

**Exemple :**

Soit $X$ une v.a qui suit la loi $\mathcal{B}(40, 0.03)$. Déterminer une approximation de $\mathcal{B}(40, 0.03)$ et calculer $P(X = 2)$ par les 2 lois.

$\mathcal{B}(40, 0.03)$ peut être approchée par $\mathcal{P}(40 \times 0.03)$ ; si $X$ suit la loi $\mathcal{P}(1.2)$, on a par Poisson
$$P(X = 2) = \frac{1.2^2 \exp[-1.2]}{2!} \approx 0.2168$$
et par Bernoulli (loi binomiale)
$$P(X = 2) = C_{40}^2 \times 0.03^2 \times 0.97^{38} \approx 0.2206$$

## [ch5-s24] Plan : Loi géométrique

(Rappel du plan, section 5 : Loi géométrique.)

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s25] Loi géométrique

On considère une épreuve dont l'issue est un succès ou un échec avec $p$ la probabilité du succès. L'épreuve est répétée une infinité de fois. Le nombre de fois nécessaire pour obtenir le premier succès est représenté par la variable aléatoire $X$.

Par exemple on lance une pièce de monnaie, avec $p$ la probabilité d'avoir face ; si c'est face qui apparaît on arrête sinon on lance la pièce une deuxième fois et ainsi de suite jusqu'à ce qu'on obtienne une face. Soit $X$ la v.a « nombre de lancers pour obtenir une face » :
$$P(X = k) = p(1 - p)^{k-1}$$
On dit que $X$ suit la loi géométrique de paramètre $p$.

## [ch5-s26] Loi géométrique

**Définition : Loi géométrique**

On dit qu'une v.a $X$ suit une loi Géométrique de paramètre $p$ ($0 < p < 1$) si :

- $X(\Omega) = \mathbb{N}^*$.
- $\forall k \in \mathbb{N}^*$, $P(\{k\}) = P(X = k) = p(1 - p)^{k-1}$.

On note $X \sim \mathcal{G}(p)$. L'espérance et la variance de $X$ sont
$$E(X) = \frac{1}{p} \quad \text{et} \quad V(X) = \frac{1 - p}{p^2}.$$

## [ch5-s27] Loi géométrique

**Remarque :**

On utilise la loi géométrique pour modéliser le nombre d'essais nécessaires avant d'obtenir le premier succès, lorsque les essais sont indépendants et que la probabilité de succès $p$ reste la même à chaque essai.

**Exemple :**

On lance une pièce jusqu'à obtenir pile. Si la probabilité d'obtenir pile est $p$, le nombre de lancers $X$ suit une loi géométrique. Avec la convention où $X$ compte le nombre d'essais, $X \in \{1, 2, 3, \dots\}$, et
$$P(X = k) = (1 - p)^{k-1} p.$$
Il faut donc $k - 1$ échecs, puis un succès au $k$e essai.

La différence avec la loi binomiale : la binomiale compte les succès en un nombre fixé d'essais ; la géométrique compte les essais jusqu'au premier succès.

## [ch5-s28] Loi géométrique

**Exemple :**

Dans une boîte, il y a $n$ cartes numérotées de 1 à $n$. On effectue des tirages successifs avec remise, jusqu'à obtenir la carte $n$. Soit $X$ le nombre de tirages effectués.

1. Quelle est la loi de $X$ ?
2. Calculer la probabilité que le nombre de cartes tirées soit égal à $x$, pour $x = 31$.
3. Quelle est la probabilité que le nombre de cartes tirées soit inférieur ou égal à 50 ? Application : $n = 100$.

## [ch5-s29] Loi géométrique

On répète, de façon indépendante, une épreuve de Bernoulli (tirage d'une carte) dans laquelle la probabilité du succès (tirer la carte numéro $n$) est $p = \frac{1}{n}$, jusqu'à l'obtention d'un succès. Le nombre de répétitions nécessaire à l'obtention d'un succès suit une loi géométrique sur $\mathbb{N}^*$ de paramètre $p$.
$$P(X = x) = p(1 - p)^{x-1} = \frac{(n - 1)^{x-1}}{n^x},$$
$$P(X = 31) = p(1 - p)^{30} = \frac{(99)^{30}}{100^{31}} = 0.0074.$$
$$P(X \le 50) = 1 - P(X > 50) = 1 - \sum_{x=51}^{+\infty} P(X = x) = 1 - \sum_{x=51}^{+\infty} p(1 - p)^{x-1} = 1 - p(1 - p)^{50}\frac{1}{1 - (1 - p)}$$
$$= 1 - (1 - p)^{50} = 1 - \frac{(n - 1)^{50}}{n^{50}} = 1 - \frac{(99)^{50}}{100^{50}} = 0.395$$

## [ch5-s30] Loi géométrique

**Proposition :**

Si $X \sim \mathcal{G}(p)$ ($0 < p < 1$) alors $\forall k \ge 1$,
$$P(X = n + k \mid X > n) = P(X = k), \quad \forall n.$$

## [ch5-s31] Plan : Loi hypergéométrique

(Rappel du plan, section 6 : Loi hypergéométrique.)

1. Loi uniforme
2. Loi Bernoulli
3. Loi Binomiale
4. Loi de poisson
5. Loi géométrique
6. Loi hypergéométrique
7. Tableaux des lois de probabilités discrètes

## [ch5-s32] Loi hypergéométrique

**Définition : Loi hypergéométrique**

On dit qu'une v.a $X$ suit une loi Hypergéométrique de paramètres $N$, $n$, $M$ si :

- $X(\Omega) \subset \{0, 1, \dots, n\}$.
- $P(X = k) = \dfrac{C_M^k C_{N-M}^{n-k}}{C_N^n}$.

On note $X \sim \mathcal{H}(N, n, M)$.

L'espérance et la variance de $X$ sont :
$$E(X) = n\frac{M}{N} \quad \text{et} \quad V(X) = n\frac{M}{N}\left(1 - \frac{M}{N}\right)\frac{N - n}{N - 1}$$

**Remarque :**

On utilise la loi hypergéométrique lorsqu'on tire un échantillon sans remise dans une population finie, et qu'on compte le nombre d'éléments ayant une caractéristique donnée.

## [ch5-s33] Loi hypergéométrique

**Remarque :**

Si les tirages sont effectués avec remise, $X \approx \mathcal{B}(n, p)$ avec $p = \frac{M}{N}$.

## [ch5-s34] Loi hypergéométrique

**Exemple :**

On prélève au hasard un échantillon de $n = 10$ pièces dans une production totale de $N = 1000$ pièces comportant en tout $M = 50$ pièces défectueuses. Quelle est la probabilité qu'il y ait exactement $k = 6$ pièces défectueuses dans l'échantillon ?

Soit $X$ le nombre de pièces défectueuses dans l'échantillon. Le nombre $X$ de pièces défectueuses dans un échantillon de $n$ pièces suit une loi hypergéométrique de paramètres $N$, $n$ et $M$ ($X \approx \mathcal{H}(N, n, M)$) donnée par :
$$P(X = k) = \frac{C_M^k C_{N-M}^{n-k}}{C_N^n} \quad \text{pour tout } k \in \{0, 1, \dots, 10 = \min(n, M)\}$$
$$P(X = 6) = \frac{C_{50}^6 C_{950}^4}{C_{1000}^{10}} = 2.3 \times 10^{-3}$$

## [ch5-s35] Tableaux des lois de probabilités discrètes

| Loi | Loi de probabilité | Espérance | Variance |
| --- | --- | --- | --- |
| Uniforme | $P(X = k) = \frac{1}{n}$, $k \in \{1, \dots, n\}$ | $\frac{n+1}{2}$ | $\frac{n^2 - 1}{12}$ |
| Bernoulli | $P(X = 1) = p$ et $P(X = 0) = 1 - p$ | $p$ | $p(1 - p)$ |
| Binomiale | $P(X = k) = C_n^k p^k (1 - p)^{n-k}$, $k \in \{0, 1, \dots, n\}$ | $np$ | $np(1 - p)$ |
| Poisson | $P(X = x) = \frac{e^{\lambda} \lambda^k}{k!}$ pour $\lambda \ge 0$ et $k \in \mathbb{N}$ | $\lambda$ | $\lambda$ |
| Géométrique | $P(X = k) = p(1 - p)^{k-1}$, $k \in \mathbb{N}^*$ | $\frac{1}{p}$ | $\frac{1 - p}{p^2}$ |
| Hypergéométrique | $P(X = k) = \frac{C_M^k C_{N-M}^{n-k}}{C_N^n}$, $k \in \{0, 1, \dots, \min(\ , M)\}$ | $n\frac{M}{N}$ | $n\frac{M}{N}\left(1 - \frac{M}{N}\right)\frac{N - n}{N - 1}$ |
