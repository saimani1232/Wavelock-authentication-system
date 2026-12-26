# Builds the one-page ICE2027 abstract (WaveLock_ICE2027_abstract.doc / .pdf) on the conference's
# abstract template (template/abstract_template_IICE2027.doc). Text from WaveLock_ICE2027.docx;
# decisions by the authors (2026-11-28): corresponding author M. Sai Mani; graphical abstract =
# the architecture figure (Fig. 1 of the paper); references = DTW, MediaPipe Hands, YuNet, SFace.
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$tpl = Join-Path $here "template\abstract_template_IICE2027.doc"
$outDoc = Join-Path $here "WaveLock_ICE2027_abstract.doc"
$outPdf = Join-Path $here "WaveLock_ICE2027_abstract.pdf"
$fig = Join-Path $here "figures\fig_architecture.png"

$title = "WaveLock: Multilayer Gesture Authentication Using Hand Anthropometrics and Neuromotor Kinematics"
$authors = @(@("M. Sai Mani", "1*"), @("D. Srikar Rao", "1"), @("Rajavarapu Gautama", "1"), @("Kandukoori Vedhamsh", "1"),
             @("V Lakshmi Chetana", "1"), @("Kamepalli S. L. Prasanna", "2"))
$aff1 = "Department of Computer Science and Engineering, School of Computing, Amrita Vishwa Vidyapeetham, Amaravati Campus, Andhra Pradesh, India"
$aff2 = "School of Computer Science and Engineering, VIT-AP University, Amaravati, Andhra Pradesh 522237, India"
$corr = "*Corresponding Author: M. Sai Mani (macherlasaimani@gmail.com)"
$abstract = "Passwords and PINs can be observed, and a copied face or hand cannot be replaced. In-air gesture systems usually compare only the hand trajectory with Dynamic Time Warping (DTW) [1] and need a depth camera or a Leap Motion controller. WaveLock runs on a standard RGB webcam. It checks a user-chosen gesture with 63-dimensional DTW, per-frame finger states, the order of finger transitions, a worst-segment check and the wrist path, and it adds five palm-normalized hand ratios, kinematic features (rhythm, jerk, mid-gesture pauses) and a face check with YuNet [3] and SFace [4]. Thresholds are calibrated per user from five enrollment recordings. On real recordings of five participants, 22 of 25 genuine leave-one-out trials and none of 100 cross-user zero-effort trials were accepted (95% interval for the latter: 0" + [char]0x2013 + "3.6%). In a simulation that replays each participant's own motion with altered hand geometry (30 trials per attack type and profile), the face check rejected every stranger and look-alike attack, but an attacker who also showed a photograph of the user was accepted in 56 of 150 trials (37%; 95% interval 30" + [char]0x2013 + "46%). The hand-geometry check matched 91 of 100 real impostor hands. These preliminary results do not establish real-world security, and liveness detection is not implemented."
$caption = "Figure 1 Graphical Abstract: WaveLock architecture. Hand landmarks from MediaPipe Hands [2] feed the gesture, hand-biometric and kinematic checks; the face is verified on frames of the same recording; access requires every check."
$refs = @(                               # each entry in parentheses: "," binds tighter than "+"
  ("[1] H. Sakoe and S. Chiba, " + [char]0x201C + "Dynamic programming algorithm optimization for spoken word recognition," + [char]0x201D + " IEEE Trans. Acoust., Speech, Signal Process., vol. 26, no. 1, pp. 43" + [char]0x2013 + "49, 1978."),
  ("[2] F. Zhang et al., " + [char]0x201C + "MediaPipe Hands: On-device real-time hand tracking," + [char]0x201D + " arXiv:2006.10214, 2020."),
  ("[3] W. Wu, H. Peng, and S. Yu, " + [char]0x201C + "YuNet: A tiny millisecond-level face detector," + [char]0x201D + " Mach. Intell. Res., vol. 20, no. 5, pp. 656" + [char]0x2013 + "665, 2023."),
  ("[4] Y. Zhong, W. Deng, J. Hu, D. Zhao, X. Li, and D. Wen, " + [char]0x201C + "SFace: Sigmoid-constrained hypersphere loss for robust face recognition," + [char]0x201D + " IEEE Trans. Image Process., vol. 30, pp. 2587" + [char]0x2013 + "2598, 2021.")
)

function SetPara($doc, $n, $text) {
  $r = $doc.Paragraphs($n).Range
  $r.MoveEnd(1, -1) | Out-Null
  $r.Text = $text
  return $doc.Paragraphs($n).Range.Start
}

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
  # edited in its own .doc format: Word hangs converting this template to .docx
  Copy-Item $tpl $outDoc -Force
  Write-Host "open"
  $doc = $word.Documents.Open($outDoc, $false, $false, $false)
  Write-Host "edit"

  # placeholder caption text box: becomes the real caption, removed from its floating position
  $box = $doc.Shapes | Where-Object { $_.Type -eq 17 } | Select-Object -First 1
  if ($box) { $box.Delete() }

  SetPara $doc 1 $title | Out-Null

  $line = ""; $marks = @()
  foreach ($a in $authors) {
    if ($line) { $line += ", " }
    $line += $a[0]
    $marks += ,@($line.Length, $a[1].Length)
    $line += $a[1]
  }
  $start = SetPara $doc 3 $line
  foreach ($m in $marks) { $doc.Range($start + $m[0], $start + $m[0] + $m[1]).Font.Superscript = $true }

  SetPara $doc 5 $aff1 | Out-Null       # the template numbers these 1. and 2.
  SetPara $doc 6 $aff2 | Out-Null
  SetPara $doc 8 $corr | Out-Null
  SetPara $doc 11 $abstract | Out-Null

  # graphical abstract in paragraph 13, caption in 14
  $p = $doc.Paragraphs(13).Range
  $p.ParagraphFormat.Alignment = 1
  $pic = $doc.InlineShapes.AddPicture($fig, $false, $true, $p)
  $ratio = $pic.Height / $pic.Width
  $pic.Width = 370; $pic.Height = 370 * $ratio
  SetPara $doc 14 $caption | Out-Null
  $cp = $doc.Paragraphs(14).Range
  $cp.Font.Size = 10; $cp.ParagraphFormat.Alignment = 1

  # references after the "References" heading
  $hdr = ($doc.Paragraphs | Where-Object { $_.Range.Text.Trim() -eq "References" } | Select-Object -First 1)
  $after = $hdr.Range.Next(4, 1)          # the empty paragraph below the heading
  $t = $after.Duplicate; $t.MoveEnd(1, -1) | Out-Null
  $t.Text = ($refs -join [string][char]13)
  $t.Font.Size = 10; $t.Font.Bold = $false; $t.ParagraphFormat.Alignment = 3

  # one page: drop the spare empty paragraphs (from the bottom up: 16, 15, 9)
  foreach ($n in 16, 15, 9) {
    if ($doc.Paragraphs($n).Range.Text.Trim() -eq "") { $doc.Paragraphs($n).Range.Delete() | Out-Null }
  }

  Write-Host "save"
  $doc.Save()
  "pages: " + $doc.ComputeStatistics(2)
  "abstract words: " + ($abstract -split "\s+").Count
  $doc.Close($false)                      # PDF: exported in a separate Word run (exporting here hangs)
} finally { $word.Quit() }
