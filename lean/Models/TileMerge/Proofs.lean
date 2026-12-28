import Models.TileMerge.Statements
namespace TileMerge

theorem mergeLine_sum (l : List Nat) : (mergeLine l).1.sum = l.sum := by
  fun_induction mergeLine l <;> simp_all <;> omega

theorem mergeLine_length (l : List Nat) : (mergeLine l).1.length ≤ l.length := by
  fun_induction mergeLine l <;> simp_all <;> omega

theorem mergeLine_pos (l : List Nat) (h : ∀ x ∈ l, 0 < x) : ∀ y ∈ (mergeLine l).1, 0 < y := by
  fun_induction mergeLine l <;> simp_all <;> omega

theorem mergeLine_gain (l : List Nat) (h : ∀ x ∈ l, 0 < x) :
    (mergeLine l).2 = 0 ↔ (mergeLine l).1.length = l.length := by
  fun_induction mergeLine l <;> simp_all
  rename_i b t _
  have := mergeLine_length t
  omega

theorem mergeLine_le (l : List Nat) (M : Nat) (h : ∀ x ∈ l, x ≤ M) :
    ∀ y ∈ (mergeLine l).1, y ≤ 2 * M := by
  fun_induction mergeLine l <;> simp_all
  · omega
  · omega
  · intro y hy; have := h y hy; omega

end TileMerge

namespace TileMerge

def ind (x : Nat) : Nat := if x = 0 then 0 else 1

def cnt (l : List Nat) : Nat := (l.filter (· != 0)).length

theorem cnt_nil : cnt [] = 0 := rfl
theorem cnt_cons (x : Nat) (l : List Nat) : cnt (x :: l) = ind x + cnt l := by
  unfold cnt ind; by_cases h : x = 0 <;> simp [h] <;> omega
theorem cnt_append (l m : List Nat) : cnt (l ++ m) = cnt l + cnt m := by
  simp [cnt, List.filter_append]
theorem ind_le (x : Nat) : ind x ≤ 1 := by unfold ind; split <;> omega
theorem ind_zero : ind 0 = 0 := rfl

theorem filter_sum (l : List Nat) : (l.filter (· != 0)).sum = l.sum := by
  induction l with
  | nil => rfl
  | cons x t ih => by_cases h : x = 0 <;> simp_all

theorem filter_pos (l : List Nat) : ∀ y ∈ l.filter (· != 0), 0 < y := by
  intro y hy; simp at hy; omega

theorem filter_le (l : List Nat) (M : Nat) (h : ∀ x ∈ l, x ≤ M) : ∀ y ∈ l.filter (· != 0), y ≤ M := by
  intro y hy; simp at hy; exact h y hy.1

theorem cnt_pos (l : List Nat) (h : ∀ x ∈ l, 0 < x) : cnt l = l.length := by
  unfold cnt; rw [List.filter_eq_self.mpr]; intro a ha; have := h a ha; simp; omega

theorem cnt_replicate (k : Nat) : cnt (List.replicate k 0) = 0 := by
  unfold cnt; simp

theorem cnt_le_length (l : List Nat) : cnt l ≤ l.length := by
  unfold cnt; exact List.length_filter_le _ _

theorem slideList_length (l : List Nat) : (slideList l).1.length = l.length := by
  unfold slideList
  have h1 := mergeLine_length (l.filter (· != 0))
  have h2 := cnt_le_length l
  unfold cnt at h2
  simp; omega

theorem slideList_sum (l : List Nat) : (slideList l).1.sum = l.sum := by
  unfold slideList; simp [mergeLine_sum, filter_sum]

theorem slideList_cnt (l : List Nat) : cnt (slideList l).1 = (mergeLine (l.filter (· != 0))).1.length := by
  unfold slideList
  simp only [cnt_append, cnt_replicate]
  rw [cnt_pos _ (mergeLine_pos _ (filter_pos l))]; simp

theorem slideList_cnt_le (l : List Nat) : cnt (slideList l).1 ≤ cnt l := by
  rw [slideList_cnt]; exact mergeLine_length _

theorem slideList_gain (l : List Nat) : (slideList l).2 = 0 ↔ cnt (slideList l).1 = cnt l := by
  rw [slideList_cnt]
  have := mergeLine_gain (l.filter (· != 0)) (filter_pos l)
  unfold slideList cnt; simpa using this

theorem slideList_le (l : List Nat) (M : Nat) (h : ∀ x ∈ l, x ≤ M) : ∀ y ∈ (slideList l).1, y ≤ 2 * M := by
  unfold slideList
  intro y hy
  simp only [List.mem_append] at hy
  rcases hy with hy | hy
  · exact mergeLine_le _ M (filter_le l M h) y hy
  · simp at hy; omega

end TileMerge

namespace TileMerge

theorem toList_ofList (l : List Nat) (h : l.length = 4) : (Row.ofList l).toList = l := by
  match l, h with
  | [a, b, c, d], _ => rfl

theorem rev_toList (r : Row) : r.rev.toList = r.toList.reverse := by
  simp [Row.rev, Row.toList]

theorem rev_rev (r : Row) : r.rev.rev = r := by cases r; rfl

theorem cnt_reverse (l : List Nat) : cnt l.reverse = cnt l := by
  simp [cnt, List.filter_reverse]

theorem slideLeft_toList (r : Row) : (slideRowLeft r).1.toList = (slideList r.toList).1 := by
  unfold slideRowLeft
  apply toList_ofList
  rw [slideList_length]; rfl

theorem slideRight_toList (r : Row) : (slideRowRight r).1.toList = (slideList r.rev.toList).1.reverse := by
  unfold slideRowRight
  simp only [rev_toList, slideLeft_toList]

/-- 行を動かす関数が満たす性質。 -/
structure GoodSlide (f : Row → Row × Nat) : Prop where
  sum : ∀ r, (f r).1.toList.sum = r.toList.sum
  cntLe : ∀ r, cnt (f r).1.toList ≤ cnt r.toList
  gain : ∀ r, (f r).2 = 0 ↔ cnt (f r).1.toList = cnt r.toList
  le : ∀ r M, (∀ x ∈ r.toList, x ≤ M) → ∀ y ∈ (f r).1.toList, y ≤ 2 * M

theorem goodLeft : GoodSlide slideRowLeft where
  sum r := by rw [slideLeft_toList, slideList_sum]
  cntLe r := by rw [slideLeft_toList]; exact slideList_cnt_le _
  gain r := by rw [slideLeft_toList]; exact slideList_gain _
  le r M h := by rw [slideLeft_toList]; exact slideList_le _ M h

theorem goodRight : GoodSlide slideRowRight where
  sum r := by
    rw [slideRight_toList, List.sum_reverse, slideList_sum, rev_toList, List.sum_reverse]
  cntLe r := by
    rw [slideRight_toList, cnt_reverse]
    have := slideList_cnt_le r.rev.toList
    rwa [rev_toList, cnt_reverse] at this
  gain r := by
    rw [slideRight_toList, cnt_reverse]
    have := slideList_gain r.rev.toList
    rw [rev_toList, cnt_reverse] at this
    rw [rev_toList]
    exact this
  le r M h := by
    rw [slideRight_toList]
    intro y hy
    rw [List.mem_reverse] at hy
    apply slideList_le _ M _ y hy
    intro x hx; rw [rev_toList, List.mem_reverse] at hx; exact h x hx

theorem board_sum (x : Board) :
    x.sum = x.r0.toList.sum + x.r1.toList.sum + x.r2.toList.sum + x.r3.toList.sum := by
  simp [Board.sum, Board.cells]; omega

theorem board_count (x : Board) :
    x.count = cnt x.r0.toList + cnt x.r1.toList + cnt x.r2.toList + cnt x.r3.toList := by
  simp only [Board.count, Board.cells, List.filter_append, List.length_append, cnt]

theorem transpose_sum (x : Board) : x.transpose.sum = x.sum := by
  simp [board_sum, Board.transpose, Row.toList]; omega

theorem transpose_count (x : Board) : x.transpose.count = x.count := by
  simp only [board_count, Board.transpose, Row.toList, cnt_cons, cnt_nil]; omega

theorem transpose_transpose (x : Board) : x.transpose.transpose = x := by
  cases x; rfl

theorem mem_cells_transpose (x : Board) (v : Nat) : v ∈ x.transpose.cells ↔ v ∈ x.cells := by
  simp [Board.cells, Board.transpose, Row.toList]; grind

theorem moveRows_sum {f} (hf : GoodSlide f) (x : Board) : (moveRows f x).1.sum = x.sum := by
  simp [moveRows, board_sum, hf.sum]

theorem moveRows_count {f} (hf : GoodSlide f) (x : Board) : (moveRows f x).1.count ≤ x.count := by
  simp only [moveRows, board_count]
  have := hf.cntLe x.r0; have := hf.cntLe x.r1; have := hf.cntLe x.r2; have := hf.cntLe x.r3
  omega

theorem moveRows_gain {f} (hf : GoodSlide f) (x : Board) :
    (moveRows f x).2 = 0 ↔ (moveRows f x).1.count = x.count := by
  simp only [moveRows, board_count]
  have := hf.cntLe x.r0; have := hf.cntLe x.r1; have := hf.cntLe x.r2; have := hf.cntLe x.r3
  have := hf.gain x.r0; have := hf.gain x.r1; have := hf.gain x.r2; have := hf.gain x.r3
  omega

theorem moveRows_le {f} (hf : GoodSlide f) (x : Board) (M : Nat) (h : ∀ v ∈ x.cells, v ≤ M) :
    ∀ v ∈ (moveRows f x).1.cells, v ≤ 2 * M := by
  intro v hv
  simp only [moveRows, Board.cells, List.mem_append] at hv
  simp only [Board.cells, List.mem_append] at h
  rcases hv with ((hv | hv) | hv) | hv
  · exact hf.le x.r0 M (fun y hy => h y (by simp [hy])) v hv
  · exact hf.le x.r1 M (fun y hy => h y (by simp [hy])) v hv
  · exact hf.le x.r2 M (fun y hy => h y (by simp [hy])) v hv
  · exact hf.le x.r3 M (fun y hy => h y (by simp [hy])) v hv

theorem sumPreserved_proved : sumPreserved := by
  intro x d
  cases d <;> simp only [move]
  · exact moveRows_sum goodLeft x
  · exact moveRows_sum goodRight x
  · rw [transpose_sum, moveRows_sum goodLeft, transpose_sum]
  · rw [transpose_sum, moveRows_sum goodRight, transpose_sum]

theorem countNotIncreasing_proved : countNotIncreasing := by
  intro x d
  cases d <;> simp only [move]
  · exact moveRows_count goodLeft x
  · exact moveRows_count goodRight x
  · rw [transpose_count]; have := moveRows_count goodLeft x.transpose; rwa [transpose_count] at this
  · rw [transpose_count]; have := moveRows_count goodRight x.transpose; rwa [transpose_count] at this

theorem gainZeroIffNoMerge_proved : gainZeroIffNoMerge := by
  intro x d
  cases d <;> simp only [move]
  · exact moveRows_gain goodLeft x
  · exact moveRows_gain goodRight x
  · rw [transpose_count]; have := moveRows_gain goodLeft x.transpose; rwa [transpose_count] at this
  · rw [transpose_count]; have := moveRows_gain goodRight x.transpose; rwa [transpose_count] at this

theorem atMostDouble_proved : atMostDouble := by
  intro x d M h
  cases d <;> simp only [move]
  · exact moveRows_le goodLeft x M h
  · exact moveRows_le goodRight x M h
  · intro v hv; rw [mem_cells_transpose] at hv
    exact moveRows_le goodLeft x.transpose M (fun y hy => h y ((mem_cells_transpose x y).mp hy)) v hv
  · intro v hv; rw [mem_cells_transpose] at hv
    exact moveRows_le goodRight x.transpose M (fun y hy => h y ((mem_cells_transpose x y).mp hy)) v hv

end TileMerge

namespace TileMerge

theorem row_stable (a b c d : Nat)
    (hl : (slideRowLeft ⟨a, b, c, d⟩).1 = ⟨a, b, c, d⟩)
    (hr : (slideRowRight ⟨a, b, c, d⟩).1 = ⟨a, b, c, d⟩) :
    (a = 0 ∧ b = 0 ∧ c = 0 ∧ d = 0) ∨ (Row.full ⟨a, b, c, d⟩ ∧ Row.noAdjEq ⟨a, b, c, d⟩) := by
  simp only [slideRowRight, slideRowLeft, slideList, Row.toList, Row.rev] at hl hr
  simp only [Row.full, Row.noAdjEq]
  by_cases ha : a = 0 <;> by_cases hb : b = 0 <;> by_cases hc : c = 0 <;> by_cases hd : d = 0 <;>
    simp [ha, hb, hc, hd, mergeLine, Row.ofList] at hl hr ⊢ <;>
    grind [Row.ofList]

theorem left_of_good (r : Row) (hf : r.full) (hn : r.noAdjEq) : (slideRowLeft r).1 = r := by
  obtain ⟨a, b, c, d⟩ := r
  simp only [Row.full, Row.noAdjEq] at hf hn
  obtain ⟨ha, hb, hc, hd⟩ := hf
  obtain ⟨h1, h2, h3⟩ := hn
  simp [slideRowLeft, slideList, Row.toList, mergeLine, Row.ofList, ha, hb, hc, hd, h1, h2, h3]

theorem rev_good (r : Row) (hf : r.full) (hn : r.noAdjEq) : r.rev.full ∧ r.rev.noAdjEq := by
  simp only [Row.full, Row.noAdjEq, Row.rev] at *; grind

theorem right_of_good (r : Row) (hf : r.full) (hn : r.noAdjEq) : (slideRowRight r).1 = r := by
  obtain ⟨h1, h2⟩ := rev_good r hf hn
  simp only [slideRowRight, left_of_good _ h1 h2, rev_rev]

theorem moveRows_id {f : Row → Row × Nat} (x : Board) (h0 : (f x.r0).1 = x.r0) (h1 : (f x.r1).1 = x.r1)
    (h2 : (f x.r2).1 = x.r2) (h3 : (f x.r3).1 = x.r3) : (moveRows f x).1 = x := by
  cases x; simp_all [moveRows]

theorem overIffStuck_proved : overIffStuck := by
  intro x hc
  constructor
  · intro ho d
    obtain ⟨f0, f1, f2, f3, n0, n1, n2, n3, t0, t1, t2, t3⟩ := ho
    have tf : x.transpose.r0.full ∧ x.transpose.r1.full ∧ x.transpose.r2.full ∧ x.transpose.r3.full := by
      simp only [Row.full, Board.transpose] at *; grind
    obtain ⟨g0, g1, g2, g3⟩ := tf
    cases d <;> simp only [move]
    · exact moveRows_id x (left_of_good _ f0 n0) (left_of_good _ f1 n1) (left_of_good _ f2 n2) (left_of_good _ f3 n3)
    · exact moveRows_id x (right_of_good _ f0 n0) (right_of_good _ f1 n1) (right_of_good _ f2 n2) (right_of_good _ f3 n3)
    · rw [moveRows_id x.transpose (left_of_good _ g0 t0) (left_of_good _ g1 t1) (left_of_good _ g2 t2) (left_of_good _ g3 t3)]
      exact transpose_transpose x
    · rw [moveRows_id x.transpose (right_of_good _ g0 t0) (right_of_good _ g1 t1) (right_of_good _ g2 t2) (right_of_good _ g3 t3)]
      exact transpose_transpose x
  · intro hs
    have hL := hs .left
    have hR := hs .right
    have hU := hs .up
    have hD := hs .down
    simp only [move] at hL hR hU hD
    have hU' : (moveRows slideRowLeft x.transpose).1 = x.transpose := by
      have := congrArg Board.transpose hU; rwa [transpose_transpose] at this
    have hD' : (moveRows slideRowRight x.transpose).1 = x.transpose := by
      have := congrArg Board.transpose hD; rwa [transpose_transpose] at this
    obtain ⟨⟨a0, b0, c0, d0⟩, ⟨a1, b1, c1, d1⟩, ⟨a2, b2, c2, d2⟩, ⟨a3, b3, c3, d3⟩⟩ := x
    simp only [moveRows, Board.transpose, Board.mk.injEq] at hL hR hU' hD'
    have s0 := row_stable _ _ _ _ hL.1 hR.1
    have s1 := row_stable _ _ _ _ hL.2.1 hR.2.1
    have s2 := row_stable _ _ _ _ hL.2.2.1 hR.2.2.1
    have s3 := row_stable _ _ _ _ hL.2.2.2 hR.2.2.2
    have u0 := row_stable _ _ _ _ hU'.1 hD'.1
    have u1 := row_stable _ _ _ _ hU'.2.1 hD'.2.1
    have u2 := row_stable _ _ _ _ hU'.2.2.1 hD'.2.2.1
    have u3 := row_stable _ _ _ _ hU'.2.2.2 hD'.2.2.2
    simp only [board_count, Row.toList, cnt_cons, cnt_nil] at hc
    simp only [gameOver, Board.transpose]
    simp only [Row.full, Row.noAdjEq] at *
    have i0 : ind 0 = 0 := rfl
    grind [ind]

end TileMerge

namespace TileMerge

theorem packed_aux (m : List Nat) (hpos : ∀ y ∈ m, 0 < y) (hlen : m.length ≤ 4) :
    (Row.ofList (m ++ List.replicate (4 - m.length) 0)).packed := by
  rcases m with _ | ⟨a, _ | ⟨b, _ | ⟨c, _ | ⟨d, _ | ⟨e, t⟩⟩⟩⟩⟩
  all_goals simp [Row.ofList, Row.packed, List.replicate] at hpos hlen ⊢
  all_goals omega

theorem packed_of_list (l : List Nat) (hl : l.length = 4) : (Row.ofList (slideList l).1).packed := by
  have h : (slideList l).1 = (mergeLine (l.filter (· != 0))).1 ++
      List.replicate (l.length - (mergeLine (l.filter (· != 0))).1.length) 0 := rfl
  rw [h, hl]
  apply packed_aux _ (mergeLine_pos _ (filter_pos l))
  have := mergeLine_length (l.filter (· != 0))
  have := cnt_le_length l
  unfold cnt at this
  omega

theorem packed_left (r : Row) : (slideRowLeft r).1.packed := by
  unfold slideRowLeft
  exact packed_of_list _ rfl

theorem packed_right (r : Row) : (slideRowRight r).1.rev.packed := by
  simp only [slideRowRight, rev_rev]; exact packed_left _

theorem slidesToEdge_proved : slidesToEdge := by
  intro x d
  cases d <;> simp only [move, packedToward, moveRows, transpose_transpose]
  · exact ⟨packed_left _, packed_left _, packed_left _, packed_left _⟩
  · exact ⟨packed_right _, packed_right _, packed_right _, packed_right _⟩
  · exact ⟨packed_left _, packed_left _, packed_left _, packed_left _⟩
  · exact ⟨packed_right _, packed_right _, packed_right _, packed_right _⟩

theorem noSpawnWhenUnchanged_proved : noSpawnWhenUnchanged := by
  intro x d k v h
  simp [step, h]

theorem cells_length (x : Board) : x.cells.length = 16 := rfl

theorem ofCells_cells (l : List Nat) (h : l.length = 16) : (Board.ofCells l).cells = l := by
  match l, h with
  | [_, _, _, _, _, _, _, _, _, _, _, _, _, _, _, _], _ => rfl

theorem count_eq_cnt (x : Board) : x.count = cnt x.cells := rfl

theorem cnt_set (l : List Nat) (i v : Nat) (hi : i < l.length) (h0 : l[i] = 0) (hv : 0 < v) :
    cnt (l.set i v) = cnt l + 1 := by
  induction l generalizing i with
  | nil => simp at hi
  | cons x t ih =>
    cases i with
    | zero =>
      simp at h0; subst h0
      rw [List.set_cons_zero, cnt_cons, cnt_cons]
      have : ind v = 1 := by unfold ind; split <;> omega
      rw [this, ind_zero]; omega
    | succ j =>
      simp [cnt_cons]
      simp at hi h0
      rw [ih j hi h0]; omega

theorem pick_mem (e : Nat) (es : List Nat) (k : Nat) : pick e es k ∈ e :: es := by
  unfold pick; exact List.getElem_mem _

theorem mem_emptyCells (x : Board) (i : Nat) (h : i ∈ emptyCells x) :
    ∃ hi : i < x.cells.length, x.cells[i] = 0 := by
  unfold emptyCells at h
  simp at h
  obtain ⟨hi, h0⟩ := h
  refine ⟨by rw [cells_length]; exact hi, ?_⟩
  rw [List.getElem?_eq_getElem (by rw [cells_length]; exact hi)] at h0
  simpa using h0

theorem oneTileWhenChanged_proved : oneTileWhenChanged := by
  intro x d k v hne hv hes
  simp only [step, hne, ite_false]
  split
  · contradiction
  · rename_i e es heq
    have hm : pick e es k ∈ emptyCells (move x d).1 := by rw [heq]; exact pick_mem e es k
    obtain ⟨hi, h0⟩ := mem_emptyCells _ _ hm
    simp only [count_eq_cnt]
    rw [ofCells_cells _ (by simp [cells_length])]
    exact cnt_set _ _ _ hi h0 hv

end TileMerge
