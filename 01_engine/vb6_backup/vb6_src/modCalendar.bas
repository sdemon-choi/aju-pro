Attribute VB_Name = "modCalendar"
Option Explicit

'Public Const MonthArray = Array(0, 21355, 42843, 64498, 86335, 108366, 130578, 152958, _
'                175471, 198077, 220728, 243370, 265955, 288432, 310767, 332928, _
'                354903, 376685, 398290, 419736, 441060, 462295, 483493, 504693, 525949)
'
''  "{ ¿‘√·Ω√¡°ø°º≠ 24¿˝±‚¿« Ω√¡°±Ó¡ˆ¿« ±Ê¿Ã - ∫– }
'' " {  yearmin := 525948.75 ; - Ω«¡¶ 1≥‚±Ê¿Ã (∫–)
''  "   yearmini := 525949 ; - ±ŸªÁƒ° (ø¿¬˜ 3456≥‚ø° 1¿œ)}
''
''"{  solorlat : array[0..24] of smallint =
''"              (315,330,345,0,15,30,45,60,75,90,105,120,135,150,165,180,195,210,
''"               225,240,255,270,285,300,315); }
'
'Public Const Monthst = Array("¿‘√·", "øÏºˆ", "∞Êƒ®", "√·∫–", "√ª∏Ì", "∞ÓøÏ", _
'           "¿‘«œ", "º“∏∏", "∏¡¡æ", "«œ¡ˆ", "º“º≠", "¥Îº≠", _
'           "¿‘√ﬂ", "√≥º≠", "πÈ∑Œ", "√ﬂ∫–", "«—∑Œ", "ªÛ∞≠", _
'           "¿‘µø", "º“º≥", "¥Îº≥", "µø¡ˆ", "º“«—", "¥Î«—", "¿‘√·")
'
'
'Public Const gan = Array("À£", "Î‡", "‹∞", "ÔÀ", "ŸÊ", "–˘", "Ã“", "„Ù", "ÏÛ", "Õ§")
'Public Const ji = Array("Ì≠", "ı‰", "ÏŸ", "Ÿ÷", "Ú„", "ﬁ”", "ÁÌ", "⁄±", "„È", "Î∑", "‚˘", "˙§")
'Public Const ganji = Array("À£Ì≠", "Î‡ı‰", "‹∞ÏŸ", "ÔÀŸ÷", "ŸÊÚ„", _
'                            "–˘ﬁ”", "Ã“ÁÌ", "„Ù⁄±", "ÏÛ„È", "Õ§Î∑", _
'                            "À£‚˘", "Î‡˙§", "‹∞Ì≠", "ÔÀı‰", "ŸÊÏŸ", _
'                            "–˘Ÿ÷", "Ã“Ú„", "„Ùﬁ”", "ÏÛÁÌ", "Õ§⁄±", _
'                            "À£„È", "Î‡Î∑", "‹∞‚˘", "ÔÀ˙§", "ŸÊÌ≠", _
'                            "–˘ı‰", "Ã“ÏŸ", "„ÙŸ÷", "ÏÛÚ„", "Õ§ﬁ”", _
'                            "À£ÁÌ", "Î‡⁄±", "‹∞„È", "ÔÀÎ∑", "ŸÊ‚˘", _
'                            "–˘˙§", "Ã“Ì≠", "„Ùı‰", "ÏÛÏŸ", "Õ§Ÿ÷", _
'                            "À£Ú„", "Î‡ﬁ”", "‹∞ÁÌ", "ÔÀ⁄±", "ŸÊ„È", _
'                            "–˘Î∑", "Ã“‚˘", "„Ù˙§", "ÏÛÌ≠", "Õ§ı‰", _
'                            "À£ÏŸ", "Î‡Ÿ÷", "‹∞Ú„", "ÔÀﬁ”", "ŸÊÁÌ", _
'                            "–˘⁄±", "Ã“„È", "„ÙÎ∑", "ÏÛ‚˘", "Õ§˙§")
'
'Public Const WeekDay = Array("¿œø‰¿œ", "ø˘ø‰¿œ", "»≠ø‰¿œ", "ºˆø‰¿œ", "∏Òø‰¿œ", "±›ø‰¿œ", "≈‰ø‰¿œ")
'Public Const s28day = Array(" «", "˘Ò", "¿˙", "€Æ", "„˝", "⁄≠", "—π", _
'                            "‘‡", "È⁄", "Â¸", "˙»", "ÍÀ", "„¯", "€˙", _
'                            "–•", "¥©", "Í÷", "Ÿ€", "˘¥", "¿⁄", "ﬂ≥", _
'                            "ÔÃ", "–°", "Í˜", "‡¯", "ÌÂ", "Ïœ", "¡¯")

Global MonthArray
Global Monthst
Global gan
Global ji
Global ganji
Global WeekDay
Global s28day

Const PI = 3.14159265358979

'  {∫¥¿⁄≥‚ ∞Ê¿Œø˘ Ω≈πÃ¿œ ±‚«ÿΩ√ - ¿‘√· }
Const unityear As Integer = 1996
Const unitmonth As Integer = 2
Const unitday   As Integer = 4
Const unithour  As Integer = 22
Const unitmin   As Integer = 8
Const unitsec   As Integer = 0

' {1996≥‚ ¿Ω∑¬ 1ø˘ 1¿œ «’ªË ¿œΩ√ }
Const unitmyear = 1996
Const unitmmonth As Integer = 2
Const unitmday As Integer = 19
Const unitmhour As Integer = 8
Const unitmmin As Integer = 30
Const unitmsec As Integer = 0
'  moonlength : cardinal= 42524 ; { =42524∫– 2.9√  }
Const moonlength = 42524
Const cardinal = 42524  ' { =42524∫– 2.9√  }
Sub DefaultSet()
    MonthArray = Array(0, 21355, 42843, 64498, 86335, 108366, 130578, 152958, _
               175471, 198077, 220728, 243370, 265955, 288432, 310767, 332928, _
               354903, 376685, 398290, 419736, 441060, 462295, 483493, 504693, 525949)
               
    
    Monthst = Array("¿‘√·", "øÏºˆ", "∞Êƒ®", "√·∫–", "√ª∏Ì", "∞ÓøÏ", _
          "¿‘«œ", "º“∏∏", "∏¡¡æ", "«œ¡ˆ", "º“º≠", "¥Îº≠", _
          "¿‘√ﬂ", "√≥º≠", "πÈ∑Œ", "√ﬂ∫–", "«—∑Œ", "ªÛ∞≠", _
          "¿‘µø", "º“º≥", "¥Îº≥", "µø¡ˆ", "º“«—", "¥Î«—", "¿‘√·")
    gan = Array("À£", "Î‡", "‹∞", "ÔÀ", "ŸÊ", "–˘", "Ã“", "„Ù", "ÏÛ", "Õ§")
    ji = Array("Ì≠", "ı‰", "ÏŸ", "Ÿ÷", "Ú„", "ﬁ”", "ÁÌ", "⁄±", "„È", "Î∑", "‚˘", "˙§")
    ganji = Array("À£Ì≠", "Î‡ı‰", "‹∞ÏŸ", "ÔÀŸ÷", "ŸÊÚ„", _
                "–˘ﬁ”", "Ã“ÁÌ", "„Ù⁄±", "ÏÛ„È", "Õ§Î∑", _
                "À£‚˘", "Î‡˙§", "‹∞Ì≠", "ÔÀı‰", "ŸÊÏŸ", _
                "–˘Ÿ÷", "Ã“Ú„", "„Ùﬁ”", "ÏÛÁÌ", "Õ§⁄±", _
                "À£„È", "Î‡Î∑", "‹∞‚˘", "ÔÀ˙§", "ŸÊÌ≠", _
                "–˘ı‰", "Ã“ÏŸ", "„ÙŸ÷", "ÏÛÚ„", "Õ§ﬁ”", _
                "À£ÁÌ", "Î‡⁄±", "‹∞„È", "ÔÀÎ∑", "ŸÊ‚˘", _
                "–˘˙§", "Ã“Ì≠", "„Ùı‰", "ÏÛÏŸ", "Õ§Ÿ÷", _
                "À£Ú„", "Î‡ﬁ”", "‹∞ÁÌ", "ÔÀ⁄±", "ŸÊ„È", _
                "–˘Î∑", "Ã“‚˘", "„Ù˙§", "ÏÛÌ≠", "Õ§ı‰", _
                "À£ÏŸ", "Î‡Ÿ÷", "‹∞Ú„", "ÔÀﬁ”", "ŸÊÁÌ", _
                "–˘⁄±", "Ã“„È", "„ÙÎ∑", "ÏÛ‚˘", "Õ§˙§")
    
    WeekDay = Array("¿œø‰¿œ", "ø˘ø‰¿œ", "»≠ø‰¿œ", "ºˆø‰¿œ", "∏Òø‰¿œ", "±›ø‰¿œ", "≈‰ø‰¿œ")
    
    s28day = Array(" «", "˘Ò", "¿˙", "€Æ", "„˝", "⁄≠", "—π", _
             "‘‡", "È⁄", "Â¸", "˙»", "ÍÀ", "„¯", "€˙", _
             "–•", "¥©", "Í÷", "Ÿ€", "˘¥", "¿⁄", "ﬂ≥", _
             "ÔÃ", "–°", "Í˜", "‡¯", "ÌÂ", "Ïœ", "¡¯")
End Sub


'{∆Ø¡°Ω√¡°ø°º≠ ∆Ø¡§Ω√¡°±Ó¡ˆ¿« ∫– - ∫Œ»£¡÷¿« }
'"// uy,umm,ud,uh,umin∞˙ y1,mo1,d1,h1,mm1ªÁ¿Ã¿« Ω√∞£(∫–)
'function  getminbytime(byval uy as Integer ,byval umm as Integer,ud,uh,umin:smallint;const y1:integer; const mo1,d1,h1,mm1:smallint):int64 ;
Function getminbytime(ByVal uy As Integer, ByVal umm As Integer, ByVal ud As Integer, ByVal uh As Integer, ByVal umin As Integer _
                       , ByVal y1 As Integer, ByVal mo1 As Integer, ByVal d1 As Integer, ByVal h1 As Integer, ByVal mm1 As Integer) As Long

  'dispday,t : int64 ;
  Dim dispday, t As Long

  dispday = disp2days(uy, umm, ud, y1, mo1, d1)
  t = dispday * 24 * 60 + (uh - h1) * 60 + (umin - mm1)
  getminbytime = t
End Function


'{1996≥‚ 2ø˘ 4¿œ 22Ω√ 8∫–∫Œ≈Õ tmin∫– ∂≥æÓ¡¯ ≥Ø¿⁄øÕ Ω√∞£¿ª ±∏«œ¥¬ «¡∑ŒΩ√¡Æ
' ∆Ø¡§Ω√¡°(udate)¿∏∑Œ∫Œ≈Õ tmin∫– ∂≥æÓ¡¯ ≥Ø¬•∏¶ ±∏«œ¥¬ «¡∑ŒΩ√¡Æ }
'procedure getdatebymin(const tmin : int64;
'                       const uyear:integer;const umonth,uday,uhour,umin:smallint;
'                       var y1:integer;var mo1,d1,h1,mi1 : smallint );
'"// uyear,umonth,uday,uhour,umin¿∏∑Œ∫Œ≈Õ tmin(∫–)∂≥¿Ã¡¯ Ω√¡°¿« ≥‚ø˘¿œΩ√∫–(≈¬æÁ∑¬)
Sub getdatebymin(ByVal tmin As Long, _
                       ByVal uyear As Integer, ByVal umonth As Integer, ByVal uday As Integer, ByVal uhour As Integer, ByVal umin As Integer, _
                       y1 As Integer, mo1 As Integer, d1 As Integer, h1 As Integer, mi1 As Integer)
  Dim t As Long
  'y1 := uyear - tmin div 525949 ;
  y1 = uyear - tmin / 525949

  If tmin >= 0 Then
    y1 = y1 + 2
    Do
      DoEvents
      y1 = y1 - 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, 1, 1, 0, 0)
    Loop Until t >= tmin
    mo1 = 13
    Do
      DoEvents
      mo1 = mo1 - 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, 1, 0, 0)
    Loop Until t >= tmin
    d1 = 32
    Do
      DoEvents
      d1 = d1 - 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, 0, 0)
    Loop Until t >= tmin
    h1 = 24
    Do
      DoEvents
      h1 = h1 - 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
    Loop Until t >= tmin
    t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
    mi1 = t - tmin
  Else
    y1 = y1 - 2
    Do
      DoEvents
      y1 = y1 + 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, 1, 1, 0, 0)
    Loop Until t < tmin
    y1 = y1 - 1
    mo1 = 0
    Do
      DoEvents
      mo1 = mo1 + 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, 1, 0, 0)
    Loop Until t < tmin
    mo1 = mo1 - 1
    d1 = 0
    Do
      DoEvents
      d1 = d1 + 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, 0, 0)
    Loop Until t < tmin
    d1 = d1 - 1
    h1 = -1
    Do
      DoEvents
      h1 = h1 + 1
      t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
    Loop Until t < tmin
    h1 = h1 - 1
    t = getminbytime(uyear, umonth, uday, uhour, umin, y1, mo1, d1, h1, 0)
    mi1 = t - tmin
  End If
End Sub

'"// solor - ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œΩ√∫–
'"// so24 - 60≥‚¿« πËºˆ, so24year
'"// so24year,so24month,so24day,so24hour - 60∞£¡ˆ¿« π¯»£
'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œΩ√∫– --->  60≥‚¿« πËºˆ,ºº¬˜,ø˘∞«(≈¬æÁ∑¬),¿œ¡¯,Ω√¡÷
'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œΩ√∫– --> ∞Ê∞˙≥‚ºˆ,60∞£¡ˆ≥‚¡÷,ø˘¡÷,¿œ¡÷,Ω√¡÷
'procedure sydtoso24yd(const soloryear:integer;const solormonth,solorday,solorhour,solormin:smallint;
'                      var so24:integer; var so24year,so24month,so24day,so24hour:shortint );
Sub sydtoso24yd(ByVal soloryear As Integer, ByVal solormonth As Integer, ByVal solorday As Integer, ByVal solorhour As Integer, ByVal solormin As Integer, _
                       so24 As Integer, so24year As Integer, so24month As Integer, so24day As Integer, so24hour As Integer)
  'displ2min : int64;
  Dim displ2min As Long
  Dim displ2day, monthmin100, J, t As Integer
  Dim i As Integer

  displ2min = getminbytime(unityear, unitmonth, unitday, unithour, unitmin, _
                            soloryear, solormonth, solorday, solorhour, solormin)
  displ2day = disp2days(unityear, unitmonth, unitday, soloryear, solormonth, solorday)
  'so24 :=  displ2min div 525949  ; { π´¿Œ≥‚(1996)¿‘√·Ω√¡°∫Œ≈Õ «ÿ¥Á¿œΩ√±Ó¡ˆ ∞Ê∞˙≥‚ºˆ }
 ' so24 = Int(displ2min / 525949)   ' { π´¿Œ≥‚(1996)¿‘√·Ω√¡°∫Œ≈Õ «ÿ¥Á¿œΩ√±Ó¡ˆ ∞Ê∞˙≥‚ºˆ }
  If displ2min > 0 Then
    so24 = Int(displ2min / 525949)
  Else
    so24 = Int(displ2min / 525949) + 1
  End If

  If displ2min >= 0 Then so24 = so24 + 1

  so24year = -1 * (so24 Mod 60)
  so24year = so24year + 12
  If so24year < 0 Then so24year = so24year + 60
  If so24year > 59 Then so24year = so24year - 60  '  { ≥‚¡÷ ±∏«‘ ≥° }

  monthmin100 = displ2min Mod 525949
  monthmin100 = 525949 - monthmin100

  If monthmin100 < 0 Then monthmin100 = monthmin100 + 525949
  If monthmin100 >= 525949 Then monthmin100 = monthmin100 - 525949

  For i = 0 To 11
    J = i * 2
    If (MonthArray(J) <= monthmin100) And (monthmin100 < MonthArray(J + 2)) Then
      so24month = i
    End If
  Next i

  i = so24month
  t = so24year Mod 10
  t = t Mod 5
  t = t * 12 + 2 + i
  so24month = t  '  { ø˘¡÷ ±∏«‘ ≥° }
  If so24month > 59 Then so24month = so24month - 60

  so24day = displ2day Mod 60
  so24day = -1 * so24day
  so24day = so24day + 7

  If so24day < 0 Then so24day = so24day + 60
  If so24day > 59 Then so24day = so24day - 60 ' { ¿œ¡÷ ±∏«‘ ≥°}

  If (solorhour = 0) Or ((solorhour = 1) And (solormin < 30)) Then i = 0

  If ((solorhour = 1) And (solormin >= 30)) Or (solorhour = 2) Or _
     ((solorhour = 3) And (solormin < 30)) Then i = 1

  If ((solorhour = 3) And (solormin >= 30)) Or (solorhour = 4) Or _
     ((solorhour = 5) And (solormin < 30)) Then i = 2

  If ((solorhour = 5) And (solormin >= 30)) Or (solorhour = 6) Or _
     ((solorhour = 7) And (solormin < 30)) Then i = 3

  If ((solorhour = 7) And (solormin >= 30)) Or (solorhour = 8) Or _
     ((solorhour = 9) And (solormin < 30)) Then i = 4

  If ((solorhour = 9) And (solormin >= 30)) Or (solorhour = 10) Or _
     ((solorhour = 11) And (solormin < 30)) Then i = 5

  If ((solorhour = 11) And (solormin >= 30)) Or (solorhour = 12) Or _
     ((solorhour = 13) And (solormin < 30)) Then i = 6

  If ((solorhour = 13) And (solormin >= 30)) Or (solorhour = 14) Or _
     ((solorhour = 15) And (solormin < 30)) Then i = 7

  If ((solorhour = 15) And (solormin >= 30)) Or (solorhour = 16) Or _
     ((solorhour = 17) And (solormin < 30)) Then i = 8

  If ((solorhour = 17) And (solormin >= 30)) Or (solorhour = 18) Or _
     ((solorhour = 19) And (solormin < 30)) Then i = 9

  If ((solorhour = 19) And (solormin >= 30)) Or (solorhour = 20) Or _
     ((solorhour = 21) And (solormin < 30)) Then i = 10

  If ((solorhour = 21) And (solormin >= 30)) Or (solorhour = 22) Or _
     ((solorhour = 23) And (solormin < 30)) Then i = 11

  If (solorhour = 23) And (solormin >= 30) Then
    so24day = so24day + 1
    If so24day = 60 Then so24day = 0
    i = 0
  End If

  t = so24day Mod 10
  t = t Mod 5
  t = t * 12 + i
  so24hour = t   ' {Ω√¡÷ ±∏«‘ ≥° }
End Sub

'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œΩ√∫–¿Ã µÈæÓ¿÷¥¬ ¿˝±‚¿« ¿Ã∏ßπ¯»£,≥‚ø˘¿œΩ√∫–¿ª æÚ¿Ω
'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œΩ√∫– --> «ÿ¥Á¿œ¿⁄∞° µÈæÓ¿÷¥¬ Ω√¿€¿˝±‚,¡ﬂ±‚,¥Ÿ¿Ω¿˝±‚
'procedure SolortoSo24(const soloryear:integer;const solormonth,solorday,solorhour,solormin : smallint;
'                      var inginame:smallint; var ingiyear:integer; var ingimonth,ingiday,ingihour,ingimin : smallint;
'                      var midname:smallint;var midyear:integer;var midmonth,midday,midhour,midmin : smallint;
'                      var outginame:smallint;var outgiyear:integer;var outgimonth,outgiday,outgihour,outgimin : smallint);
Sub SolortoSo24(ByVal soloryear As Integer, ByVal solormonth As Integer, ByVal solorday As Integer, ByVal solorhour As Integer, ByVal solormin As Integer, _
                      inginame As Integer, ingiyear As Integer, ingimonth As Integer, ingiday As Integer, ingihour As Integer, ingimin As Integer, _
                      midname As Integer, midyear As Integer, midmonth As Integer, midday As Integer, midhour As Integer, midmin As Integer, _
                      outginame As Integer, outgiyear As Integer, outgimonth As Integer, outgiday As Integer, outgihour As Integer, outgimin As Integer)

  Dim i, monthmin100, J As Integer
  'tmin,displ2min : int64;
  Dim tmin, displ2min As Long
  Dim y1 As Integer
  'mo1,d1,h1,mi1 : smallint;
  Dim mo1 As Integer, d1 As Integer, h1 As Integer, mi1 As Integer
  Dim so24 As Integer
  'so24year,so24month,so24day,so24hour:shortint;
  Dim so24year As Integer
  Dim so24month As Integer
  Dim so24day As Integer
  Dim so24hour As Integer

  Call sydtoso24yd(soloryear, solormonth, solorday, solorhour, solormin, _
              so24, so24year, so24month, so24day, so24hour)
  displ2min = getminbytime(unityear, unitmonth, unitday, unithour, unitmin, _
                            soloryear, solormonth, solorday, solorhour, solormin)

  monthmin100 = displ2min Mod 525949
  monthmin100 = 525949 - monthmin100

  If monthmin100 < 0 Then monthmin100 = monthmin100 + 525949
  If monthmin100 >= 525949 Then monthmin100 = monthmin100 - 525949

  i = so24month Mod 12 - 2
  If i = -2 Then i = 10
  If i = -1 Then i = 11

  inginame = i * 2
  midname = i * 2 + 1
  outginame = i * 2 + 2

  J = i * 2
  tmin = displ2min + (monthmin100 - MonthArray(J))
  Call getdatebymin(tmin, unityear, unitmonth, unitday, unithour, unitmin, y1, mo1, d1, h1, mi1)

  ingiyear = y1
  ingimonth = mo1
  ingiday = d1
  ingihour = h1
  ingimin = mi1

  tmin = displ2min + monthmin100 - MonthArray(J + 1)
  Call getdatebymin(tmin, unityear, unitmonth, unitday, unithour, unitmin, y1, mo1, d1, h1, mi1)

  midyear = y1
  midmonth = mo1
  midday = d1
  midhour = h1
  midmin = mi1

  tmin = displ2min + monthmin100 - MonthArray(J + 2)
  Call getdatebymin(tmin, unityear, unitmonth, unitday, unithour, unitmin, y1, mo1, d1, h1, mi1)

  outgiyear = y1
  outgimonth = mo1
  outgiday = d1
  outgihour = h1
  outgimin = mi1
End Sub

'"//πÃ¡ˆ¿« ∞¢µµ∏¶ 0~360µµ ¿Ã≥ª∑Œ ∏∏µÎ
'function degreelow(const d:extended)extended
Function degreelow(ByVal d As Double) As Double
'i int64
'di extended
Dim i As Long
Dim di As Double
  di = d
 ' i = trunc(di)
  i = Round(di)
  'i = i div 360
  i = i / 360
  
  di = di - (360 * i)

  Do While ((di >= 360) Or (di < 0))
    DoEvents
    If di > 0 Then
        di = di - 360
    Else
        di = di + 360
    End If
  Loop
  degreelow = di
End Function

Function trunc(ByVal di As Integer) As Integer
'≥°¿⁄∏Æ ¿˝ªË «‘ºˆ
trunc = di
End Function


'"// ≈¬æÁ»≤∞Ê∞˙ ¥ﬁ»≤∞Ê¿« ¬˜¿Ã
'"// = 0  «’ªË
'"// =180  ∏¡
'function moonsundegree(dayextended)extended
Function moonsundegree(ByVal day As Double) As Double
  'sl , smin, sminangle, sd, sreal, ml, mmin, mminangle, msangle, msdangle, md, mreal extended
  Dim sl, smin, sminangle, sd, sreal, ml, mmin, mminangle, msangle, msdangle, md, mreal
'begin { 1996≥‚ ±‚¡ÿ }
  sl = day * 0.98564736 + 278.956807 '{ ∆Ú±’ »≤∞Ê }
  smin = 282.869498 + 0.00004708 * day '{±Ÿ¿œ¡° »≤∞Ê }
  sminangle = PI * (sl - smin) / 180 '{±Ÿ¡°¿Ã∞¢ }
  sd = 1.919 * Sin(sminangle) + 0.02 * Sin(2 * sminangle) '{ »≤∞Ê¬˜ }
  sreal = degreelow(sl + sd)  '{ ¡¯»≤∞Ê }

  ml = 27.836584 + 13.17639648 * day '{ ∆Ú±’»≤∞Ê }
  mmin = 280.425774 + 0.11140356 * day '{ ±Ÿ¡ˆ¡° »≤∞Ê }
  mminangle = PI * (ml - mmin) / 180 '{ ±Ÿ¡°¿Ã∞¢ }
  msangle = 202.489407 - 0.05295377 * day '{ ±≥¡°»≤∞Ê }
  msdangle = PI * (ml - msangle) / 180 '{ ±≥¡°¿Ã∞¢ } ' { »≤∞Ê¬˜ }
  md = 5.068889 * Sin(mminangle) + 0.146111 * Sin(2 * mminangle) + 0.01 * Sin(3 * mminangle) _
       - 0.238056 * Sin(sminangle) - 0.087778 * Sin(mminangle + sminangle) _
       + 0.048889 * Sin(mminangle - sminangle) - 0.129722 * Sin(2 * msdangle) _
       - 0.011111 * Sin(2 * msdangle - mminangle) - 0.012778 * Sin(2 * msdangle + mminangle)
  mreal = degreelow(ml + md)  '{ ¡¯»≤∞Ê }
  moonsundegree = degreelow(mreal - sreal)
End Function


'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œ¿Ã µÈæÓ¿÷¥¬ ≈¬¿Ωø˘¿« Ω√¿€«’ªË¿œ¡ˆ,∏¡¿œΩ√,≥°«’ªË¿œΩ√
'"{ syear,smonth,sday¿« ¿¸»ƒ «’ªË¿œΩ√,∏¡¿œΩ√ π◊ «’ªË¿œΩ√ }
'procedure getlunarfirst(const syear:integer;const smonth,sday:smallint;
'                        var year:integer;var month,day,hour,min:smallint;
'                        var yearm:integer;var monthm,daym,hourm,minm:smallint;
'                        var year1:integer;var month1,day1,hour1,min1:smallint);
Sub getlunarfirst(ByVal syear As Integer, ByVal smonth As Integer, ByVal sday As Integer, _
                        year As Integer, month As Integer, day As Integer, hour As Integer, min As Integer, _
                        yearm As Integer, monthm As Integer, daym As Integer, hourm As Integer, minm As Integer, _
                        year1 As Integer, month1 As Integer, day1 As Integer, hour1 As Integer, min1 As Integer)
'  dm,dem,
'  d , de, pd extended
'  i int64
Dim dm, dem
Dim d, de, pd
Dim i As Long

  dm = disp2days(syear, smonth, sday, 1995, 12, 31)
  dem = moonsundegree(dm)

  d = dm
  de = dem

  Do While (de > 13.5)
    DoEvents
    d = d - 1
    de = moonsundegree(d)
  Loop

  Do While (de > 1)
    DoEvents
    d = d - 0.04166666666
    de = moonsundegree(d)
  Loop

  Do While (de < 359.99)
    DoEvents
    d = d - 0.000694444
    de = moonsundegree(d)
  Loop

  d = d + 0.375

  d = d * 1440
  'i = -1 * trunc(d)
  i = -1 * Round(d)
  
  Call getdatebymin(i, 1995, 12, 31, 0, 0, year, month, day, hour, min)

  d = dm
  de = dem

  Do While (de < 346.5)
    DoEvents
    d = d + 1
    de = moonsundegree(d)
  Loop

  Do While (de < 359)
    DoEvents
    d = d + 0.04166666666
    de = moonsundegree(d)
  Loop

  Do While (de > 0.01)
    DoEvents
    d = d + 0.000694444
    de = moonsundegree(d)
  Loop

  pd = d

  d = d + 0.375

  d = d * 1440
  'i = -1 * trunc(d)
  i = -1 * Round(d)
  
  Call getdatebymin(i, 1995, 12, 31, 0, 0, year1, month1, day1, hour1, min1)

  If (smonth = month1) And (sday = day1) Then
    year = year1
    month = month1
    day = day1
    hour = hour1
    min = min1

    d = pd

    Do While (de < 347)
      DoEvents
      d = d + 1
      de = moonsundegree(d)
    Loop
    Do While (de < 359)
      DoEvents
      d = d + 0.04166666666
      de = moonsundegree(d)
    Loop
    Do While (de > 0.01)
      DoEvents
      d = d + 0.000694444
      de = moonsundegree(d)
    Loop

    d = d + 0.375
    d = d * 1440
    'i = -1 * trunc(d)
    i = -1 * Round(d)
    Call getdatebymin(i, 1995, 12, 31, 0, 0, year1, month1, day1, hour1, min1)
  End If

  d = disp2days(year, month, day, 1995, 12, 31) '// ¿Ω∑¬ √ «œ∑Á
  d = d + 12 '//¿Ω∑¬ 12¿œ
  de = moonsundegree(d)

  Do While (de < 166.5)
    DoEvents
    d = d + 1
    de = moonsundegree(d)
  Loop

  Do While (de < 179)
    DoEvents
    d = d + 0.04166666666
    de = moonsundegree(d)
  Loop

  Do While (de < 179.99)
    DoEvents
    d = d + 0.000694444
    de = moonsundegree(d)
  Loop

  d = d + 0.375

  d = d * 1440
  'i = -1 * trunc(d)
  i = -1 * Round(d)
  Call getdatebymin(i, 1995, 12, 31, 0, 0, yearm, monthm, daym, hourm, minm)

End Sub

'"//  ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œ--> ¿Ω∑¬ ≥‚ø˘¿œ,¿±¥ﬁ,¥Îº“
'"// ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œ --> ≈¬¿Ω≈¬æÁ∑¬ ≥‚,ø˘,¿œ, ∆Ú/¿±, ¥Î/º“
'procedure solortolunar(const solyear:integer;solmon,solday:smallint;
'                       var lyear:integer;var lmonth,lday:smallint;
'                       var lmoonyun,largemonth:boolean);
Sub solortolunar(ByVal solyear As Integer, ByVal solmon As Integer, ByVal solday As Integer, _
                       lyear As Integer, lmonth As Integer, lday As Integer, _
                       lmoonyun As Boolean, largemonth As Boolean)
'  s0:int64 ;
'  i : shortint;
  Dim s0 As Long
  Dim i As Integer
  Dim lnp As Boolean, lnp2 As Boolean
  Dim ingiyear As Integer, midyear1 As Integer, midyear2 As Integer, outgiyear As Integer
'  inginame,ingimonth,ingiday,ingihour,ingimin,
'  midname1,midmonth1,midday1,midhour1,midmin1,
'  midname2,midmonth2,midday2,midhour2,midmin2,
'  outginame,outgimonth,outgiday,outgihour,outgimin : smallint;
'  smomonth,smoday,smohour,smomin :smallint;
  Dim inginame As Integer, ingimonth As Integer, ingiday As Integer, ingihour As Integer, ingimin As Integer
  Dim midname1 As Integer, midmonth1 As Integer, midday1 As Integer, midhour1 As Integer, midmin1 As Integer
  Dim midname2 As Integer, midmonth2 As Integer, midday2 As Integer, midhour2 As Integer, midmin2 As Integer
  Dim outginame As Integer, outgimonth As Integer, outgiday As Integer, outgihour As Integer, outgimin As Integer
  Dim smomonth As Integer, smoday As Integer, smohour As Integer, smomin As Integer
  Dim smoyear As Integer, y0 As Integer, y1 As Integer
'  mo0,d0,h0,mi0,
'  mo1,d1,h1,mi1 : smallint;
  Dim mo0 As Integer, d0 As Integer, h0 As Integer, mi0 As Integer
  Dim mo1 As Integer, d1 As Integer, h1 As Integer, mi1 As Integer

  Call getlunarfirst(solyear, solmon, solday, _
                smoyear, smomonth, smoday, smohour, smomin, _
                y0, mo0, d0, h0, mi0, _
                y1, mo1, d1, h1, mi1)

  lday = disp2days(solyear, solmon, solday, smoyear, smomonth, smoday) + 1

  i = Abs(disp2days(smoyear, smomonth, smoday, y1, mo1, d1))
  If i = 30 Then largemonth = True
  If i = 29 Then largemonth = False
'  {true,i,lnp, }
  Call SolortoSo24(smoyear, smomonth, smoday, smohour, smomin, _
              inginame, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
              midname1, midyear1, midmonth1, midday1, midhour1, midmin1, _
              outginame, outgiyear, outgimonth, outgiday, outgihour, outgimin)

  midname2 = midname1 + 2
  If midname2 > 24 Then midname2 = 1
  s0 = MonthArray(midname2) - MonthArray(midname1)
  If s0 < 0 Then s0 = s0 + 525949
  s0 = -1 * s0

  Call getdatebymin(s0, midyear1, midmonth1, midday1, midhour1, midmin1, _
                   midyear2, midmonth2, midday2, midhour2, midmin2)

  If ((midmonth1 = smomonth) And (midday1 >= smoday)) Or ((midmonth1 = mo1) And (midday1 < d1)) Then
    'lmonth=(midname1-1) div 2+1
    lmonth = (midname1 - 1) / 2 + 1
    lmoonyun = False
  Else
    If ((midmonth2 = mo1) And (midday2 < d1)) Or ((midmonth2 = smomonth) And (midday2 >= smoday)) Then
      'lmonth=(midname2-1) div 2 + 1
      lmonth = (midname2 - 1) / 2 + 1
      lmoonyun = False
    Else
      If (smomonth < midmonth2) And (midmonth2 < mo1) Then
        'lmonth =(midname2-1) div 2 + 1
        lmonth = (midname2 - 1) / 2 + 1
        lmoonyun = False
      Else
'        lmonth=(midname1-1) div 2 + 1
        lmonth = (midname1 - 1) / 2 + 1
        lmoonyun = True
      End If
    End If
  End If

  lyear = smoyear
  If (lmonth = 12) And (smomonth = 1) Then lyear = lyear - 1

  If ((lmonth = 11) And lmoonyun) Or (lmonth = 12) Or (lmonth < 6) Then
    Call getdatebymin(2880, smoyear, smomonth, smoday, smohour, smomin, _
                       midyear1, midmonth1, midday1, midhour1, midmin1)

    Call solortolunar(midyear1, midmonth1, midday1, _
                 outgiyear, outgimonth, outgiday, lnp, lnp2)

    outgiday = lmonth - 1
    If outgiday = 0 Then outgiday = 12

    If outgiday = outgimonth Then
      If lmoonyun Then lmoonyun = False
    Else
      If lmoonyun Then
        If lmonth <> outgimonth Then
          lmonth = lmonth - 1
          If lmonth = 0 Then lyear = lyear - 1
          If lmonth = 0 Then lmonth = 12
          lmoonyun = False
        End If
      Else
        If lmonth = outgimonth Then
          lmoonyun = True
        Else
          lmonth = lmonth - 1
          If lmonth = 0 Then lyear = lyear - 1
          If lmonth = 0 Then lmonth = 12
        End If
      End If
    End If
  End If

End Sub

'"//  ¿Ω∑¬ ≥‚ø˘¿œ¿±¥ﬁ-->±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œ
'"// ≈¬¿Ω≈¬æÁ∑¬ ≥‚ø˘¿œ,∆Ú/¿± --> ±◊∑π∞Ì∏Æ∑¬ ≥‚ø˘¿œ
'procedure lunartosolar(const lyear:integer;lmonth,lday:smallint;
'                       const moonyun:boolean;
'                       var syear:integer;var smonth,sday:smallint);
Sub lunartosolar(ByVal lyear As Integer, ByVal lmonth As Integer, ByVal lday As Integer, ByVal moonyun As Boolean, _
                       syear As Integer, smonth As Integer, sday As Integer)
  Dim lnp As Boolean, lnp2 As Boolean
'  inginame,ingimonth,ingiday,ingihour,ingimin : smallint;
'  midname,midmonth,midday,midhour,midmin : smallint;
'  outginame,outgimonth,outgiday,outgihour,outgimin : smallint   ;
'  tmin : int64 ;
  Dim inginame As Integer, ingimonth As Integer, ingiday As Integer, ingihour As Integer, ingimin As Integer
  Dim midname As Integer, midmonth As Integer, midday As Integer, midhour As Integer, midmin As Integer
  Dim outginame As Integer, outgimonth As Integer, outgiday As Integer, outgihour As Integer, outgimin As Integer
  Dim tmin  As Long
  Dim year0 As Integer, year1 As Integer, lyear2 As Integer, ingiyear As Integer, midyear As Integer, outgiyear As Integer
'  month0,day0,hour0,min0 :smallint;
'  month1,day1,hour1,min1 :smallint;
'  lmonth2,lday2,hour,min:smallint;
  Dim month0 As Integer, day0 As Integer, hour0 As Integer, min0 As Integer
  Dim month1 As Integer, day1 As Integer, hour1 As Integer, min1 As Integer
  Dim lmonth2 As Integer, lday2 As Integer, hour As Integer, min As Integer
  Dim aaa As Long
  
  Call SolortoSo24(lyear, 2, 15, 0, 0, _
              inginame, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
              midname, midyear, midmonth, midday, midhour, midmin, _
              outginame, outgiyear, outgimonth, outgiday, outgihour, outgimin)

  midname = lmonth * 2 - 1
  tmin = -1 * MonthArray(midname)
  Call getdatebymin(tmin, ingiyear, ingimonth, ingiday, ingihour, ingimin, _
               midyear, midmonth, midday, midhour, midmin)

  Call getlunarfirst(midyear, midmonth, midday, _
                outgiyear, outgimonth, outgiday, hour, min, _
                year0, month0, day0, hour0, min0, _
                year1, month1, day1, hour1, min1)

  Call solortolunar(outgiyear, outgimonth, outgiday, _
               lyear2, lmonth2, lday2, _
               lnp, lnp2)
  
  aaa = -1440
  If (lyear = lyear2) And (lmonth = lmonth2) Then
 ' begin  { ∆Ú¥ﬁ,¿±¥ﬁ }
    tmin = aaa * lday + 10
    
    Call getdatebymin(tmin, outgiyear, outgimonth, outgiday, 0, 0, _
                 syear, smonth, sday, hour, min)

    If moonyun Then
      Call solortolunar(year1, month1, day1, _
                   lyear2, lmonth2, lday2, _
                   lnp, lnp2)
      If (lyear2 = lyear) And (lmonth = lmonth2) Then
        tmin = aaa * lday + 10
        Call getdatebymin(tmin, year1, month1, day1, 0, 0, _
                     syear, smonth, sday, hour, min)
      End If
    End If
  Else
  'begin   {¡ﬂ±‚∞° µŒπ¯µÁ ¥ﬁ¿« ¿¸»ƒ }
    Call solortolunar(year1, month1, day1, _
                 lyear2, lmonth2, lday2, _
                 lnp, lnp2)
    If (lyear2 = lyear) And (lmonth = lmonth2) Then
      tmin = aaa * lday + 10
      Call getdatebymin(tmin, year1, month1, day1, 0, 0, _
                   syear, smonth, sday, hour, min)
    End If
  End If

End Sub

'"// ±◊∑π∞Ì∏Æ∑¬ ≥Ø¬•->ø‰¿œ
'"// ø‰¿œ±∏«œ±‚
Function getweekday(ByVal syear As Integer, ByVal smonth As Integer, ByVal sday As Integer) As Integer
Dim d, i As Long

  d = disp2days(syear, smonth, sday, unityear, unitmonth, unitday)
  'i = d div 7
  i = d / 7
  d = d - (i * 7)

  Do While ((d > 6) Or (d < 0))
    DoEvents
    If d > 6 Then
        d = d - 7
    Else
        d = d + 7
    End If
  Loop

  If d < 0 Then d = d + 7
 ' result = d
  getweekday = d
End Function

'"// ±◊∑π∞Ì∏Æ∑¬≥Ø¬•->28ºˆ æÚ¿Ω
'// 28ºˆ ±∏«œ±‚
'function get28sday(const syear integer const smonth,sday:smallint)smallint
Function get28sday(ByVal syear As Integer, ByVal smonth As Integer, ByVal sday As Integer) As Integer
  Dim d, i As Long

  d = disp2days(syear, smonth, sday, unityear, unitmonth, unitday)
  'i = d div 28
  i = d / 28
  d = d - (i * 28)

  Do While ((d > 27) Or (d < 0))
    DoEvents
    If d > 27 Then
        d = d - 28
    Else
        d = d + 28
    End If
  Loop
  d = d - 11
  If d < 0 Then d = d + 28
 ' result = d
  get28sday = d
End Function

'"{ year¿« 1ø˘ 1¿œ∫Œ≈Õ year¿« monthø˘, day¿œ±Ó¡ˆ¿« ≥Øºˆ∞ËªÍ }
Function disptimeday(ByVal nyear As Integer, ByVal nmonth As Integer, ByVal nday As Integer) As Integer
Dim i, e   As Integer

  e = 0
  For i = 1 To nmonth - 1
    e = e + 31
    If (i = 2) Or (i = 4) Or (i = 6) Or (i = 9) Or (i = 11) Then e = e - 1

    If i = 2 Then
      e = e - 2
      If nyear Mod 4 = 0 Then e = e + 1
      If nyear Mod 100 = 0 Then e = e - 1
      If nyear Mod 400 = 0 Then e = e + 1
      If nyear Mod 4000 = 0 Then e = e - 1
    End If
  Next i
  disptimeday = e + nday
End Function

'"{y1,m1,d1¿œ∫Œ≈Õ y2,m2,d2±Ó¡ˆ¿« ¿œºˆ ∞ËªÍ }
Function disp2days(ByVal y1 As Integer, ByVal m1 As Integer, ByVal d1 As Integer, ByVal y2 As Integer, ByVal m2 As Integer, ByVal d2 As Integer) As Long
Dim p1, p2, p1n, pp1, pp2, pr, i, dis, ppp1, ppp2 As Long

  If y2 > y1 Then
    p2 = disptimeday(y2, m2, d2)
    p1 = disptimeday(y1, m1, d1)
    p1n = disptimeday(y1, 12, 31)
    pp1 = y1: pp2 = y2
    pr = -1
  Else
    p1 = disptimeday(y2, m2, d2)
    p1n = disptimeday(y2, 12, 31)
    p2 = disptimeday(y1, m1, d1)
    pp1 = y2: pp2 = y1
    pr = 1
  End If

  If y2 = y1 Then
    dis = p2 - p1
  Else
    dis = p1n - p1
    ppp1 = pp1 + 1
    ppp2 = pp2 - 1

    i = dis
'"(*  ppp2 := 1990 ;
' "   i := 0;   *)
'
'"(*  for k := ppp1 to ppp2 do  { º”µµ∞≥º±∫Œ∫– }
'"   begin
'"      dis := dis + disptimeday(k,12,31);
'"{     i :=  i + disptimeday(k,12,31); }
'"    end;  *)

    Do While ppp1 <= ppp2
      DoEvents
      
      If (ppp1 = -9000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 4014377
      End If
      
      If (ppp1 = -8000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 3649135
      End If
      
      If (ppp1 = -7000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 3283893
      End If
      
      If (ppp1 = -6000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 2918651
      End If
      
      If (ppp1 = -5000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 2553408
      End If
      
      If (ppp1 = -4000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 2188166
      End If
      
      If (ppp1 = -3000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1822924
      End If


      If (ppp1 = -2000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1457682
      End If
      
      If (ppp1 = -1750) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1366371
      End If
      
      If (ppp1 = -1500) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1275060
      End If
      If (ppp1 = -1250) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1183750
      End If
      If (ppp1 = -1000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1092439
      End If
      If (ppp1 = -750) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 1001128
      End If
      If (ppp1 = -500) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 909818
      End If
      If (ppp1 = -250) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 818507
      End If
      If (ppp1 = 0) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 727197
      End If
      If (ppp1 = 250) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 635887
      End If
      If (ppp1 = 500) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 544576
      End If
      If (ppp1 = 750) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 453266
      End If
      If (ppp1 = 1000) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 361955
      End If
      If (ppp1 = 1250) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 270644
      End If
      If (ppp1 = 1500) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 179334
      End If
      If (ppp1 = 1750) And (ppp2 > 1990) Then
        ppp1 = 1991
        i = i + 88023
      End If

      i = i + disptimeday(ppp1, 12, 31)
      ppp1 = ppp1 + 1
      
    Loop
    
    dis = i

    dis = dis + p2
    dis = dis * pr
  End If
  
 disp2days = dis
End Function



