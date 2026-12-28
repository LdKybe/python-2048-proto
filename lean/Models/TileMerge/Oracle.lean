import Models.TileMerge.Defs
open TileMerge

/- 標準入力の1行ごとに1つの問い合わせを読み、1行で答える。
  move <L|R|U|D> <16個の数>          → 16個の数 と 点数
  step <L|R|U|D> <k> <v> <16個の数>  → 16個の数 と 点数
  over <16個の数>                     → true または false -/

def parseDir : String → Option Dir
  | "L" => some .left | "R" => some .right | "U" => some .up | "D" => some .down
  | _ => none

def showBoard (x : Board) (s : Nat) : String :=
  String.intercalate " " ((x.cells ++ [s]).map toString)

def answer (line : String) : String :=
  let ws := (line.splitOn " ").filter (· ≠ "")
  let nums (l : List String) : Option (List Nat) := l.mapM String.toNat?
  match ws with
  | "move" :: d :: rest =>
    match parseDir d, nums rest with
    | some d, some cs => if cs.length = 16 then
        let m := move (Board.ofCells cs) d; showBoard m.1 m.2 else "error"
    | _, _ => "error"
  | "step" :: d :: k :: v :: rest =>
    match parseDir d, k.toNat?, v.toNat?, nums rest with
    | some d, some k, some v, some cs => if cs.length = 16 then
        let m := step (Board.ofCells cs) d k v; showBoard m.1 m.2 else "error"
    | _, _, _, _ => "error"
  | "over" :: rest =>
    match nums rest with
    | some cs => if cs.length = 16 then (if gameOver (Board.ofCells cs) then "true" else "false") else "error"
    | none => "error"
  | _ => "error"

partial def loop (h : IO.FS.Stream) (o : IO.FS.Stream) : IO Unit := do
  let line ← h.getLine
  if line.isEmpty then return
  let t := line.trimAsciiEnd.toString
  if !t.isEmpty then
    o.putStrLn (answer t)
    o.flush
  loop h o

def main : IO Unit := do
  loop (← IO.getStdin) (← IO.getStdout)
