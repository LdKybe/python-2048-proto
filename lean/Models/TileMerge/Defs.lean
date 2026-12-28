/-
python2048 のルールのモデル（requirements.md の 1.3, 2.1–2.6, 3.1, 3.2, 4.2 による）。
空いているマスは 0 で表します。
-/
namespace TileMerge

/-- 隙間を詰めた1列を、移動する方向の端（先頭）から順に合体させる。
戻り値は、合体後の列と、合体で加わる点数。合体してできたタイルは、もう一度合体しない。 -/
def mergeLine : List Nat → List Nat × Nat
  | a :: b :: t =>
    if a = b then ((a + b) :: (mergeLine t).1, a + b + (mergeLine t).2)
    else (a :: (mergeLine (b :: t)).1, (mergeLine (b :: t)).2)
  | l => (l, 0)

/-- 1列を先頭の方向に滑らせる。空きを除いて合体させ、残りを空きで埋める。 -/
def slideList (l : List Nat) : List Nat × Nat :=
  let m := mergeLine (l.filter (· != 0))
  (m.1 ++ List.replicate (l.length - m.1.length) 0, m.2)

/-- 盤面の1行（左から a, b, c, d）。 -/
structure Row where
  a : Nat
  b : Nat
  c : Nat
  d : Nat
  deriving DecidableEq, Repr

def Row.toList (r : Row) : List Nat := [r.a, r.b, r.c, r.d]

def Row.ofList : List Nat → Row
  | [a, b, c, d] => ⟨a, b, c, d⟩
  | _ => ⟨0, 0, 0, 0⟩

def Row.rev (r : Row) : Row := ⟨r.d, r.c, r.b, r.a⟩

/-- 行を左に動かす。 -/
def slideRowLeft (r : Row) : Row × Nat :=
  let s := slideList r.toList
  (Row.ofList s.1, s.2)

/-- 行を右に動かす。 -/
def slideRowRight (r : Row) : Row × Nat :=
  let s := slideRowLeft r.rev
  (s.1.rev, s.2)

/-- 4×4 の盤面（上から r0, r1, r2, r3）。 -/
structure Board where
  r0 : Row
  r1 : Row
  r2 : Row
  r3 : Row
  deriving DecidableEq, Repr

def Board.transpose (x : Board) : Board :=
  ⟨⟨x.r0.a, x.r1.a, x.r2.a, x.r3.a⟩, ⟨x.r0.b, x.r1.b, x.r2.b, x.r3.b⟩,
   ⟨x.r0.c, x.r1.c, x.r2.c, x.r3.c⟩, ⟨x.r0.d, x.r1.d, x.r2.d, x.r3.d⟩⟩

def Board.cells (x : Board) : List Nat :=
  x.r0.toList ++ x.r1.toList ++ x.r2.toList ++ x.r3.toList

def Board.sum (x : Board) : Nat := x.cells.sum

/-- タイルの枚数（0 でないマスの数）。 -/
def Board.count (x : Board) : Nat := (x.cells.filter (· != 0)).length

def Board.ofCells : List Nat → Board
  | [a0, b0, c0, d0, a1, b1, c1, d1, a2, b2, c2, d2, a3, b3, c3, d3] =>
    ⟨⟨a0, b0, c0, d0⟩, ⟨a1, b1, c1, d1⟩, ⟨a2, b2, c2, d2⟩, ⟨a3, b3, c3, d3⟩⟩
  | _ => ⟨⟨0, 0, 0, 0⟩, ⟨0, 0, 0, 0⟩, ⟨0, 0, 0, 0⟩, ⟨0, 0, 0, 0⟩⟩

inductive Dir where
  | left
  | right
  | up
  | down
  deriving DecidableEq, Repr

def moveRows (f : Row → Row × Nat) (x : Board) : Board × Nat :=
  let s0 := f x.r0
  let s1 := f x.r1
  let s2 := f x.r2
  let s3 := f x.r3
  (⟨s0.1, s1.1, s2.1, s3.1⟩, s0.2 + s1.2 + s2.2 + s3.2)

/-- 1回の操作。動いた後の盤面と、その操作で加わる点数。 -/
def move (x : Board) : Dir → Board × Nat
  | .left => moveRows slideRowLeft x
  | .right => moveRows slideRowRight x
  | .up =>
    let m := moveRows slideRowLeft x.transpose
    (m.1.transpose, m.2)
  | .down =>
    let m := moveRows slideRowRight x.transpose
    (m.1.transpose, m.2)

def Row.full (r : Row) : Prop := r.a ≠ 0 ∧ r.b ≠ 0 ∧ r.c ≠ 0 ∧ r.d ≠ 0
def Row.noAdjEq (r : Row) : Prop := r.a ≠ r.b ∧ r.b ≠ r.c ∧ r.c ≠ r.d

/-- ゲームオーバー: 空いているマスがなく、上下左右に隣り合う同じ数字のタイルもない。 -/
def gameOver (x : Board) : Prop :=
  x.r0.full ∧ x.r1.full ∧ x.r2.full ∧ x.r3.full ∧
  x.r0.noAdjEq ∧ x.r1.noAdjEq ∧ x.r2.noAdjEq ∧ x.r3.noAdjEq ∧
  x.transpose.r0.noAdjEq ∧ x.transpose.r1.noAdjEq ∧
  x.transpose.r2.noAdjEq ∧ x.transpose.r3.noAdjEq

instance (r : Row) : Decidable r.full := by unfold Row.full; infer_instance
instance (r : Row) : Decidable r.noAdjEq := by unfold Row.noAdjEq; infer_instance
instance (x : Board) : Decidable (gameOver x) := by unfold gameOver; infer_instance

/-- 空いているマスの位置（0..15、上の行から、左から順）。 -/
def emptyCells (x : Board) : List Nat :=
  (List.range 16).filter fun i => x.cells[i]! == 0

/-- 空いているマスの一覧 es から、k 番目（es の長さで割った余り）を選ぶ。 -/
def pick (e : Nat) (es : List Nat) (k : Nat) : Nat :=
  (e :: es)[k % (es.length + 1)]'(Nat.mod_lt _ (Nat.succ_pos _))

/-- 1回の操作の後の盤面と点数。盤面が変わったときだけ、空いているマスの1つに数字 v のタイルを置く。
無作為な選択（どの空きか、2 か 4 か）は、k と v で外から与える。 -/
def step (x : Board) (d : Dir) (k v : Nat) : Board × Nat :=
  let m := move x d
  if m.1 = x then (x, 0)
  else
    match emptyCells m.1 with
    | [] => m
    | e :: es => (Board.ofCells (m.1.cells.set (pick e es k) v), m.2)

end TileMerge
