import Models.TileMerge.Defs
namespace TileMerge

/-- 行の中で、空いているマスの後ろ（右）にタイルがない。 -/
def Row.packed (r : Row) : Prop :=
  (r.a = 0 → r.b = 0) ∧ (r.b = 0 → r.c = 0) ∧ (r.c = 0 → r.d = 0)

/-- 盤面が、方向 d の端に向かって詰まっている: 移動の方向に見て、空いているマスの先にタイルがない。 -/
def packedToward (x : Board) : Dir → Prop
  | .left => x.r0.packed ∧ x.r1.packed ∧ x.r2.packed ∧ x.r3.packed
  | .right => x.r0.rev.packed ∧ x.r1.rev.packed ∧ x.r2.rev.packed ∧ x.r3.rev.packed
  | .up => x.transpose.r0.packed ∧ x.transpose.r1.packed ∧ x.transpose.r2.packed ∧ x.transpose.r3.packed
  | .down => x.transpose.r0.rev.packed ∧ x.transpose.r1.rev.packed ∧
      x.transpose.r2.rev.packed ∧ x.transpose.r3.rev.packed

-- 動かしても、盤面のタイルの数字の合計は変わらない（合体しても数は消えも増えもしない）。
-- どの盤面 x とどの方向 d でも、動いた後の盤面の合計は、元の盤面の合計に等しい。
def sumPreserved : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).1.sum = x.sum

-- 動かしても、タイルの枚数は増えない（新しいタイルは、動いた後に別に置かれる）。
-- 動いた後の盤面の、0 でないマスの数は、元の盤面の数以下。
def countNotIncreasing : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).1.count ≤ x.count

-- スコアが増えないのは、合体が1回も起きなかったときだけ。
-- 操作で加わる点数が 0 であることと、タイルの枚数が変わらないことは同じ。
def gainZeroIffNoMerge : Prop :=
  ∀ (x : Board) (d : Dir), (move x d).2 = 0 ↔ (move x d).1.count = x.count

-- 合体してできたタイルは、同じ操作の中でもう一度合体しない。
-- 盤面のどの数字も M 以下なら、動いた後のどの数字も 2 × M 以下。
def atMostDouble : Prop :=
  ∀ (x : Board) (d : Dir) (M : Nat),
    (∀ v ∈ x.cells, v ≤ M) → ∀ v ∈ (move x d).1.cells, v ≤ 2 * M

-- タイルは、ほかのタイルか盤面の端に当たるまで滑る。
-- 方向 d に動いた後の盤面は、方向 d に詰まっている。
def slidesToEdge : Prop :=
  ∀ (x : Board) (d : Dir), packedToward (move x d).1 d

-- ゲームオーバーの条件（空きがなく、隣り合う同じ数字もない）は、どの方向にも動かせないことと同じ。
-- タイルが1枚以上ある盤面 x で、gameOver x と「4方向のどれに動かしても盤面が変わらない」は同値。
def overIffStuck : Prop :=
  ∀ (x : Board), 0 < x.count → (gameOver x ↔ ∀ d : Dir, (move x d).1 = x)

-- 盤面が変わらない操作では、新しいタイルは置かれず、点数も加わらない。
-- 動かしても変わらない盤面では、step は元の盤面と 0 点を返す（k と v に関係なく）。
def noSpawnWhenUnchanged : Prop :=
  ∀ (x : Board) (d : Dir) (k v : Nat), (move x d).1 = x → step x d k v = (x, 0)

-- 盤面が変わる操作では、新しいタイルがちょうど1枚加わる。
-- 動いて変わった盤面に空きがあれば、step の後のタイルの枚数は、動いた後の枚数より1多い（v が 0 でないとき）。
def oneTileWhenChanged : Prop :=
  ∀ (x : Board) (d : Dir) (k v : Nat), (move x d).1 ≠ x → 0 < v →
    emptyCells (move x d).1 ≠ [] → (step x d k v).1.count = (move x d).1.count + 1

end TileMerge
