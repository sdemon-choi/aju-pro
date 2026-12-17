Attribute VB_Name = "modSaju"
Option Explicit
Global Const 오행갑 = "양목"
Global Const 오행을 = "음목"
Global Const 오행병 = "양화"
Global Const 오행정 = "음화"
Global Const 오행무 = "양토"
Global Const 오행기 = "음토"
Global Const 오행경 = "양금"
Global Const 오행신 = "음금"
Global Const 오행임 = "양수"
Global Const 오행계 = "음수"

Global Const 오행자 = "양수"
Global Const 오행축 = "음토"
Global Const 오행인 = "양목"
Global Const 오행묘 = "음목"
Global Const 오행진 = "양토"
Global Const 오행사 = "양화"
Global Const 오행오 = "음화"
Global Const 오행미 = "음토"
Global Const 오행지지신 = "양금"
Global Const 오행유 = "음금"
Global Const 오행술 = "양토"
Global Const 오행해 = "음수"

Global Const 갑 = 0
Global Const 을 = 1
Global Const 병 = 2
Global Const 정 = 3
Global Const 무 = 4
Global Const 기 = 5
Global Const 경 = 6
Global Const 신 = 7
Global Const 임 = 8
Global Const 계 = 9

Global Const 자 = 0
Global Const 축 = 1
Global Const 인 = 2
Global Const 묘 = 3
Global Const 진 = 4
Global Const 사 = 5
Global Const 오 = 6
Global Const 미 = 7
Global Const 지지신 = 8
Global Const 유 = 9
Global Const 술 = 10
Global Const 해 = 11

Global gGongMang(2) As Integer

Function GetSiJu(ByVal mGan As Integer) As Integer
    Select Case mGan
        Case 갑, 기
            GetSiJu = 갑
        Case 을, 경
            GetSiJu = 병
        Case 병, 신
            GetSiJu = 무
        Case 정, 임
            GetSiJu = 경
        Case 무, 계
            GetSiJu = 임
    End Select

End Function

Function GetGanjiNo(ByVal mGan As String) As Integer
    Select Case mGan
        Case "甲", "子"
            GetGanjiNo = 자
        Case "乙", "丑"
            GetGanjiNo = 축
        Case "丙", "寅"
            GetGanjiNo = 인
        Case "丁", "卯"
            GetGanjiNo = 묘
        Case "戊", "辰"
            GetGanjiNo = 진
        Case "己", "巳"
            GetGanjiNo = 사
        Case "庚", "午"
            GetGanjiNo = 오
        Case "辛", "未"
            GetGanjiNo = 미
        Case "壬", "申"
            GetGanjiNo = 지지신
        Case "癸", "酉"
            GetGanjiNo = 유
        Case "戌"
            GetGanjiNo = 술
        Case "亥"
            GetGanjiNo = 해
        Case Else
            GetGanjiNo = -1
    End Select

End Function


Function GetOH(ByVal GanJiNo As Integer, ByVal bGan As Boolean) As String
    If bGan Then
        Select Case (GanJiNo)
            Case 갑:
                GetOH = "木 +"
            Case 을:
                GetOH = "木 -"
            Case 병:
                GetOH = "火 +"
            Case 정:
                GetOH = "火 -"
            Case 무:
                GetOH = "土 +"
            Case 기:
                GetOH = "土 +"
            Case 경:
                GetOH = "金 +"
            Case 신:
                GetOH = "金 -"
            Case 임:
                GetOH = "水 +"
            Case 계:
                GetOH = "水 -"
        End Select
    Else
        Select Case (GanJiNo)
            Case 자:
                GetOH = "水 -"
            Case 축:
                GetOH = "土 -"
            Case 인:
                GetOH = "木 +"
            Case 묘:
                GetOH = "木 -"
            Case 진:
                GetOH = "土 -"
            Case 사:
                GetOH = "火 +"
            Case 오:
                GetOH = "火 -"
            Case 미:
                GetOH = "土 -"
            Case 지지신:
                GetOH = "金 +"
            Case 유:
                GetOH = "金 -"
            Case 술:
                GetOH = "土 -"
            Case 해:
                GetOH = "水 -"
        End Select
    End If
End Function

Public Sub 합충파형해(ByVal jiji As Integer, ByVal sNo As Integer)
Dim 합 As String
Dim 충 As String
Dim 파 As String
Dim 형 As String
Dim 해_1 As String

Select Case (jiji)
     Case 자:
         합 = ji(1) ' "축"
         충 = ji(6) ' "오"
         파 = ji(9) ' "유"
         형 = ji(3) ' "묘"
         해_1 = ji(7) ' "미"
     Case 축:
         합 = ji(0) ' "자"
         충 = ji(7) ' "미"
         파 = ji(4) ' "진"
         형 = ji(10) ' "술"
         해_1 = ji(6) ' "오"
     Case 인:
         합 = ji(11) ' "해"
         충 = ji(8) ' "신"
         파 = ji(11) ' "해"
         형 = ji(5) ' "사"
         해_1 = ji(5) ' "사"
     Case 묘:
         합 = ji(10) ' "술"
         충 = ji(9) ' "유"
         파 = ji(6) ' "오"
         형 = ji(0) ' "자"
         해_1 = ji(4) ' "진"
     Case 진:
         합 = ji(9) ' "유"
         충 = ji(10) ' "술"
         파 = ji(1) ' "축"
         형 = ji(4) ' "진"
         해_1 = ji(3) ' "묘"
     Case 사:
         합 = ji(8) ' "신"
         충 = ji(11) ' "해"
         파 = ji(8) ' "신"
         형 = ji(2) ' "인"
         해_1 = ji(2) ' "인"
     Case 오:
         합 = ji(7) ' "미"
         충 = ji(0) ' "자"
         파 = ji(3) ' "묘"
         형 = ji(6) ' "오"
         해_1 = ji(1) ' "축"
     Case 미:
         합 = ji(6) ' "오"
         충 = ji(1) ' "축"
         파 = ji(10) ' "술"
         형 = ji(10) ' "술"
         해_1 = ji(0) ' "자"
     Case 지지신:
         합 = ji(5) ' "사"
         충 = ji(2) ' "인"
         파 = ji(5) ' "사"
         형 = ji(5) ' "사"
         해_1 = ji(11) ' "해"
     Case 유:
         합 = ji(4) ' "진"
         충 = ji(3) ' "묘"
         파 = ji(0) ' "자"
         형 = ji(9) ' "유"
         해_1 = ji(10) ' "술"
     Case 술:
         합 = ji(3) ' "묘"
         충 = ji(4) ' "진"
         파 = ji(7) ' "미"
         형 = ji(7) ' "미"
         해_1 = ji(9) ' "유"
     Case 해:
         합 = ji(2) ' "인"
         충 = ji(5) ' "사"
         파 = ji(2) ' "인"
         형 = ji(11) ' "해"
         해_1 = ji(8) ' "신"
End Select

If sNo = 0 Then
     frmSaju.lblyearHCP(0).Caption = 합
     frmSaju.lblyearHCP(1).Caption = 충
     frmSaju.lblyearHCP(2).Caption = 파
     frmSaju.lblyearHCP(3).Caption = 형
     frmSaju.lblyearHCP(4).Caption = 해_1
ElseIf sNo = 1 Then
     frmSaju.lblMonthHCP(0).Caption = 합
     frmSaju.lblMonthHCP(1).Caption = 충
     frmSaju.lblMonthHCP(2).Caption = 파
     frmSaju.lblMonthHCP(3).Caption = 형
     frmSaju.lblMonthHCP(4).Caption = 해_1
ElseIf sNo = 2 Then
     frmSaju.lblDayHCP(0).Caption = 합
     frmSaju.lblDayHCP(1).Caption = 충
     frmSaju.lblDayHCP(2).Caption = 파
     frmSaju.lblDayHCP(3).Caption = 형
     frmSaju.lblDayHCP(4).Caption = 해_1
Else
     frmSaju.lblTimeHCP(0).Caption = 합
     frmSaju.lblTimeHCP(1).Caption = 충
     frmSaju.lblTimeHCP(2).Caption = 파
     frmSaju.lblTimeHCP(3).Caption = 형
     frmSaju.lblTimeHCP(4).Caption = 해_1
End If

End Sub
 
Function Sinsal12(ByVal ref As Integer, ByVal ji As Integer) As String
Dim temp As Integer

    If ref = 자 Or ref = 신 Or ref = 진 Then
         temp = 1
    ElseIf ref = 사 Or ref = 유 Or ref = 축 Then
         temp = 2
    ElseIf ref = 인 Or ref = 오 Or ref = 술 Then
         temp = 3
    Else
         temp = 4
    End If
    
    Select Case (temp)
         Case 1:
             If ji = 사 Then
                Sinsal12 = "겁살"
             ElseIf ji = 오 Then
                Sinsal12 = "재살"
             ElseIf ji = 미 Then
                Sinsal12 = "천살"
             ElseIf ji = 지지신 Then
                Sinsal12 = "지살"
             ElseIf ji = 유 Then
                Sinsal12 = "년살"
             ElseIf ji = 술 Then
                Sinsal12 = "월살"
             ElseIf ji = 해 Then
                Sinsal12 = "망신살"
             ElseIf ji = 자 Then
                Sinsal12 = "장성살"
             ElseIf ji = 축 Then
                Sinsal12 = "반안살"
             ElseIf ji = 인 Then
                Sinsal12 = "역마살"
             ElseIf ji = 묘 Then
                Sinsal12 = "육화살"
             ElseIf ji = 진 Then
                Sinsal12 = "화개살"
             End If
         Case 2:
             If ji = 인 Then
                Sinsal12 = "겁살"
             ElseIf ji = 묘 Then
                Sinsal12 = "재살"
             ElseIf ji = 진 Then
                Sinsal12 = "천살"
             ElseIf ji = 사 Then
                Sinsal12 = "지살"
             ElseIf ji = 오 Then
                Sinsal12 = "년살"
             ElseIf ji = 미 Then
                Sinsal12 = "월살"
             ElseIf ji = 지지신 Then
                Sinsal12 = "망신살"
             ElseIf ji = 유 Then
                Sinsal12 = "장성살"
             ElseIf ji = 술 Then
                Sinsal12 = "반안살"
             ElseIf ji = 해 Then
                Sinsal12 = "역마살"
             ElseIf ji = 자 Then
                Sinsal12 = "육화살"
             ElseIf ji = 축 Then
                Sinsal12 = "화개살"
             End If
         Case 3:
             If ji = 해 Then
                Sinsal12 = "겁살"
             ElseIf ji = 자 Then
                Sinsal12 = "재살"
             ElseIf ji = 축 Then
                Sinsal12 = "천살"
             ElseIf ji = 인 Then
                Sinsal12 = "지살"
             ElseIf ji = 묘 Then
                Sinsal12 = "년살"
             ElseIf ji = 진 Then
                Sinsal12 = "월살"
             ElseIf ji = 사 Then
                Sinsal12 = "망신살"
             ElseIf ji = 오 Then
                Sinsal12 = "장성살"
             ElseIf ji = 미 Then
                Sinsal12 = "반안살"
             ElseIf ji = 지지신 Then
                Sinsal12 = "역마살"
             ElseIf ji = 유 Then
                Sinsal12 = "육화살"
             ElseIf ji = 술 Then
                Sinsal12 = "화개살"
             End If
         Case 4:
             If ji = 지지신 Then
                Sinsal12 = "겁살"
             ElseIf ji = 유 Then
                Sinsal12 = "재살"
             ElseIf ji = 술 Then
                Sinsal12 = "천살"
             ElseIf ji = 해 Then
                Sinsal12 = "지살"
             ElseIf ji = 자 Then
                Sinsal12 = "년살"
             ElseIf ji = 축 Then
                Sinsal12 = "월살"
             ElseIf ji = 인 Then
                Sinsal12 = "망신살"
             ElseIf ji = 묘 Then
                Sinsal12 = "장성살"
             ElseIf ji = 진 Then
                Sinsal12 = "반안살"
             ElseIf ji = 사 Then
                Sinsal12 = "역마살"
             ElseIf ji = 오 Then
                Sinsal12 = "육화살"
             ElseIf ji = 미 Then
                Sinsal12 = "화개살"
             End If
             
    End Select

End Function


Function Un12(ByVal ref As Integer, ByVal ji As Integer) As String

Select Case (ref)
      Case 갑:
         If ji = 해 Then
            Un12 = "장생"
         ElseIf ji = 자 Then
            Un12 = "목욕"
         ElseIf ji = 축 Then
            Un12 = "관대"
         ElseIf ji = 인 Then
            Un12 = "건록"
         ElseIf ji = 묘 Then
            Un12 = "상왕"
         ElseIf ji = 진 Then
            Un12 = "쇠"
         ElseIf ji = 사 Then
            Un12 = "병"
         ElseIf ji = 오 Then
            Un12 = "사"
         ElseIf ji = 미 Then
            Un12 = "묘"
         ElseIf ji = 지지신 Then
            Un12 = "절"
         ElseIf ji = 유 Then
            Un12 = "태"
         ElseIf ji = 술 Then
            Un12 = "양"
         End If
      Case 을:
         If ji = 오 Then
            Un12 = "장생"
         ElseIf ji = 사 Then
            Un12 = "목욕"
         ElseIf ji = 진 Then
            Un12 = "관대"
         ElseIf ji = 묘 Then
            Un12 = "건록"
         ElseIf ji = 인 Then
            Un12 = "상왕"
         ElseIf ji = 축 Then
            Un12 = "쇠"
         ElseIf ji = 자 Then
            Un12 = "병"
         ElseIf ji = 해 Then
            Un12 = "사"
         ElseIf ji = 술 Then
            Un12 = "묘"
         ElseIf ji = 유 Then
            Un12 = "절"
         ElseIf ji = 지지신 Then
            Un12 = "태"
         ElseIf ji = 미 Then
            Un12 = "양"
         End If
      Case 병:
         If ji = 인 Then
            Un12 = "장생"
         ElseIf ji = 묘 Then
            Un12 = "목욕"
         ElseIf ji = 진 Then
            Un12 = "관대"
         ElseIf ji = 사 Then
            Un12 = "건록"
         ElseIf ji = 오 Then
            Un12 = "상왕"
         ElseIf ji = 미 Then
            Un12 = "쇠"
         ElseIf ji = 지지신 Then
            Un12 = "병"
         ElseIf ji = 유 Then
            Un12 = "사"
         ElseIf ji = 술 Then
            Un12 = "묘"
         ElseIf ji = 해 Then
            Un12 = "절"
         ElseIf ji = 자 Then
            Un12 = "태"
         ElseIf ji = 축 Then
            Un12 = "양"
         End If
      Case 정:
         If ji = 유 Then
            Un12 = "장생"
         ElseIf ji = 지지신 Then
            Un12 = "목욕"
         ElseIf ji = 미 Then
            Un12 = "관대"
         ElseIf ji = 오 Then
            Un12 = "건록"
         ElseIf ji = 사 Then
            Un12 = "상왕"
         ElseIf ji = 진 Then
            Un12 = "쇠"
         ElseIf ji = 묘 Then
            Un12 = "병"
         ElseIf ji = 인 Then
            Un12 = "사"
         ElseIf ji = 축 Then
            Un12 = "묘"
         ElseIf ji = 자 Then
            Un12 = "절"
         ElseIf ji = 해 Then
            Un12 = "태"
         ElseIf ji = 술 Then
            Un12 = "양"
         End If
      Case 무:
         If ji = 인 Then
            Un12 = "장생"
         ElseIf ji = 묘 Then
            Un12 = "목욕"
         ElseIf ji = 진 Then
            Un12 = "관대"
         ElseIf ji = 사 Then
            Un12 = "건록"
         ElseIf ji = 오 Then
            Un12 = "상왕"
         ElseIf ji = 미 Then
            Un12 = "쇠"
         ElseIf ji = 지지신 Then
            Un12 = "병"
         ElseIf ji = 유 Then
            Un12 = "사"
         ElseIf ji = 술 Then
            Un12 = "묘"
         ElseIf ji = 해 Then
            Un12 = "절"
         ElseIf ji = 자 Then
            Un12 = "태"
         ElseIf ji = 축 Then
            Un12 = "양"
         End If
      Case 기:
         If ji = 유 Then
            Un12 = "장생"
         ElseIf ji = 지지신 Then
            Un12 = "목욕"
         ElseIf ji = 미 Then
            Un12 = "관대"
         ElseIf ji = 오 Then
            Un12 = "건록"
         ElseIf ji = 사 Then
            Un12 = "상왕"
         ElseIf ji = 진 Then
            Un12 = "쇠"
         ElseIf ji = 묘 Then
            Un12 = "병"
         ElseIf ji = 인 Then
            Un12 = "사"
         ElseIf ji = 축 Then
            Un12 = "묘"
         ElseIf ji = 자 Then
            Un12 = "절"
         ElseIf ji = 해 Then
            Un12 = "태"
         ElseIf ji = 술 Then
            Un12 = "양"
         End If
      Case 경:
         If ji = 사 Then
            Un12 = "장생"
         ElseIf ji = 오 Then
            Un12 = "목욕"
         ElseIf ji = 미 Then
            Un12 = "관대"
         ElseIf ji = 지지신 Then
            Un12 = "건록"
         ElseIf ji = 유 Then
            Un12 = "상왕"
         ElseIf ji = 술 Then
            Un12 = "쇠"
         ElseIf ji = 해 Then
            Un12 = "병"
         ElseIf ji = 자 Then
            Un12 = "사"
         ElseIf ji = 축 Then
            Un12 = "묘"
         ElseIf ji = 인 Then
            Un12 = "절"
         ElseIf ji = 묘 Then
            Un12 = "태"
         ElseIf ji = 진 Then
            Un12 = "양"
         End If
      Case 신:
         If ji = 자 Then
            Un12 = "장생"
         ElseIf ji = 해 Then
            Un12 = "목욕"
         ElseIf ji = 술 Then
            Un12 = "관대"
         ElseIf ji = 유 Then
            Un12 = "건록"
         ElseIf ji = 지지신 Then
            Un12 = "상왕"
         ElseIf ji = 미 Then
            Un12 = "쇠"
         ElseIf ji = 오 Then
            Un12 = "병"
         ElseIf ji = 사 Then
            Un12 = "사"
         ElseIf ji = 진 Then
            Un12 = "묘"
         ElseIf ji = 묘 Then
            Un12 = "절"
         ElseIf ji = 인 Then
            Un12 = "태"
         ElseIf ji = 축 Then
            Un12 = "양"
         End If
      Case 임:
         If ji = 지지신 Then
            Un12 = "장생"
         ElseIf ji = 유 Then
            Un12 = "목욕"
         ElseIf ji = 술 Then
            Un12 = "관대"
         ElseIf ji = 해 Then
            Un12 = "건록"
         ElseIf ji = 자 Then
            Un12 = "상왕"
         ElseIf ji = 축 Then
            Un12 = "쇠"
         ElseIf ji = 인 Then
            Un12 = "병"
         ElseIf ji = 묘 Then
            Un12 = "사"
         ElseIf ji = 진 Then
            Un12 = "묘"
         ElseIf ji = 사 Then
            Un12 = "절"
         ElseIf ji = 오 Then
            Un12 = "태"
         ElseIf ji = 미 Then
            Un12 = "양"
         End If
      Case 계:
         If ji = 묘 Then
            Un12 = "장생"
         ElseIf ji = 인 Then
            Un12 = "목욕"
         ElseIf ji = 축 Then
            Un12 = "관대"
         ElseIf ji = 자 Then
            Un12 = "건록"
         ElseIf ji = 해 Then
            Un12 = "상왕"
         ElseIf ji = 술 Then
            Un12 = "쇠"
         ElseIf ji = 유 Then
            Un12 = "병"
         ElseIf ji = 지지신 Then
            Un12 = "사"
         ElseIf ji = 미 Then
            Un12 = "묘"
         ElseIf ji = 오 Then
            Un12 = "절"
         ElseIf ji = 사 Then
            Un12 = "태"
         ElseIf ji = 진 Then
            Un12 = "양"
         End If
   
End Select
End Function


Function 월의심천_천간(ByVal ref As Integer, ByVal other As Integer) As String
Select Case (ref)
       Case 갑:
           If other = 갑 Then
               월의심천_천간 = "비견"
           ElseIf other = 을 Then
               월의심천_천간 = "비겁"
           ElseIf other = 병 Then
               월의심천_천간 = "식신"
           ElseIf other = 정 Then
               월의심천_천간 = "상관"
           ElseIf other = 무 Then
               월의심천_천간 = "편재"
           ElseIf other = 기 Then
               월의심천_천간 = "정재"
           ElseIf other = 경 Then
               월의심천_천간 = "편관"
           ElseIf other = 신 Then
               월의심천_천간 = "정관"
           ElseIf other = 임 Then
               월의심천_천간 = "편인"
           ElseIf other = 계 Then
               월의심천_천간 = "정인"
           End If
       Case 을:
           If other = 갑 Then
               월의심천_천간 = "비겁"
           ElseIf other = 을 Then
               월의심천_천간 = "비견"
           ElseIf other = 병 Then
               월의심천_천간 = "상관"
           ElseIf other = 정 Then
               월의심천_천간 = "식신"
           ElseIf other = 무 Then
               월의심천_천간 = "정재"
           ElseIf other = 기 Then
               월의심천_천간 = "편재"
           ElseIf other = 경 Then
               월의심천_천간 = "정관"
           ElseIf other = 신 Then
               월의심천_천간 = "편관"
           ElseIf other = 임 Then
               월의심천_천간 = "정인"
           ElseIf other = 계 Then
               월의심천_천간 = "편인"
           End If
       Case 병:
           If other = 갑 Then
               월의심천_천간 = "편인"
           ElseIf other = 을 Then
               월의심천_천간 = "정인"
           ElseIf other = 병 Then
               월의심천_천간 = "비견"
           ElseIf other = 정 Then
               월의심천_천간 = "비겁"
           ElseIf other = 무 Then
               월의심천_천간 = "식신"
           ElseIf other = 기 Then
               월의심천_천간 = "상관"
           ElseIf other = 경 Then
               월의심천_천간 = "편재"
           ElseIf other = 신 Then
               월의심천_천간 = "정재"
           ElseIf other = 임 Then
               월의심천_천간 = "편관"
           ElseIf other = 계 Then
               월의심천_천간 = "정관"
           End If
       Case 정:
           If other = 갑 Then
               월의심천_천간 = "정인"
           ElseIf other = 을 Then
               월의심천_천간 = "편인"
           ElseIf other = 병 Then
               월의심천_천간 = "비겁"
           ElseIf other = 정 Then
               월의심천_천간 = "비견"
           ElseIf other = 무 Then
               월의심천_천간 = "상관"
           ElseIf other = 기 Then
               월의심천_천간 = "식신"
           ElseIf other = 경 Then
               월의심천_천간 = "정재"
           ElseIf other = 신 Then
               월의심천_천간 = "편재"
           ElseIf other = 임 Then
               월의심천_천간 = "정관"
           ElseIf other = 계 Then
               월의심천_천간 = "편관"
           End If
       Case 무:
           If other = 갑 Then
               월의심천_천간 = "편관"
           ElseIf other = 을 Then
               월의심천_천간 = "정관"
           ElseIf other = 병 Then
               월의심천_천간 = "편인"
           ElseIf other = 정 Then
               월의심천_천간 = "정인"
           ElseIf other = 무 Then
               월의심천_천간 = "비견"
           ElseIf other = 기 Then
               월의심천_천간 = "비겁"
           ElseIf other = 경 Then
               월의심천_천간 = "식신"
           ElseIf other = 신 Then
               월의심천_천간 = "상관"
           ElseIf other = 임 Then
               월의심천_천간 = "편재"
           ElseIf other = 계 Then
               월의심천_천간 = "정재"
           End If
       Case 기:
           If other = 갑 Then
               월의심천_천간 = "정관"
           ElseIf other = 을 Then
               월의심천_천간 = "편관"
           ElseIf other = 병 Then
               월의심천_천간 = "정인"
           ElseIf other = 정 Then
               월의심천_천간 = "편인"
           ElseIf other = 무 Then
               월의심천_천간 = "비겁"
           ElseIf other = 기 Then
               월의심천_천간 = "비견"
           ElseIf other = 경 Then
               월의심천_천간 = "상관"
           ElseIf other = 신 Then
               월의심천_천간 = "식신"
           ElseIf other = 임 Then
               월의심천_천간 = "정재"
           ElseIf other = 계 Then
               월의심천_천간 = "편재"
           End If
       Case 경:
           If other = 갑 Then
               월의심천_천간 = "편재"
           ElseIf other = 을 Then
               월의심천_천간 = "정재"
           ElseIf other = 병 Then
               월의심천_천간 = "편관"
           ElseIf other = 정 Then
               월의심천_천간 = "정관"
           ElseIf other = 무 Then
               월의심천_천간 = "편인"
           ElseIf other = 기 Then
               월의심천_천간 = "정인"
           ElseIf other = 경 Then
               월의심천_천간 = "비견"
           ElseIf other = 신 Then
               월의심천_천간 = "비겁"
           ElseIf other = 임 Then
               월의심천_천간 = "식신"
           ElseIf other = 계 Then
               월의심천_천간 = "상관"
           End If
       Case 신:
           If other = 갑 Then
               월의심천_천간 = "정재"
           ElseIf other = 을 Then
               월의심천_천간 = "편재"
           ElseIf other = 병 Then
               월의심천_천간 = "정관"
           ElseIf other = 정 Then
               월의심천_천간 = "편관"
           ElseIf other = 무 Then
               월의심천_천간 = "정인"
           ElseIf other = 기 Then
               월의심천_천간 = "편인"
           ElseIf other = 경 Then
               월의심천_천간 = "비겁"
           ElseIf other = 신 Then
               월의심천_천간 = "비견"
           ElseIf other = 임 Then
               월의심천_천간 = "상관"
           ElseIf other = 계 Then
               월의심천_천간 = "식신"
           End If
       Case 임:
           If other = 갑 Then
               월의심천_천간 = "식신"
           ElseIf other = 을 Then
               월의심천_천간 = "상관"
           ElseIf other = 병 Then
               월의심천_천간 = "편재"
           ElseIf other = 정 Then
               월의심천_천간 = "정재"
           ElseIf other = 무 Then
               월의심천_천간 = "편관"
           ElseIf other = 기 Then
               월의심천_천간 = "정관"
           ElseIf other = 경 Then
               월의심천_천간 = "편인"
           ElseIf other = 신 Then
               월의심천_천간 = "정인"
           ElseIf other = 임 Then
               월의심천_천간 = "비견"
           ElseIf other = 계 Then
               월의심천_천간 = "비겁"
           End If
       Case 계:
           If other = 갑 Then
               월의심천_천간 = "상관"
           ElseIf other = 을 Then
               월의심천_천간 = "식신"
           ElseIf other = 병 Then
               월의심천_천간 = "정재"
           ElseIf other = 정 Then
               월의심천_천간 = "편재"
           ElseIf other = 무 Then
               월의심천_천간 = "정관"
           ElseIf other = 기 Then
               월의심천_천간 = "편관"
           ElseIf other = 경 Then
               월의심천_천간 = "정인"
           ElseIf other = 신 Then
               월의심천_천간 = "편인"
           ElseIf other = 임 Then
               월의심천_천간 = "비겁"
           ElseIf other = 계 Then
               월의심천_천간 = "비견"
           End If
           
End Select
End Function

Function 월의심천_2(ByVal ref As Integer, ByVal other As String) As String
Select Case (ref)
       Case 갑:
           If other = 오행갑 Then
               월의심천_2 = "비견"
           ElseIf other = 오행을 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행병 Then
               월의심천_2 = "식신"
           ElseIf other = 오행정 Then
               월의심천_2 = "상관"
           ElseIf other = 오행무 Then
               월의심천_2 = "편재"
           ElseIf other = 오행기 Then
               월의심천_2 = "정재"
           ElseIf other = 오행경 Then
               월의심천_2 = "편관"
           ElseIf other = 오행신 Then
               월의심천_2 = "정관"
           ElseIf other = 오행임 Then
               월의심천_2 = "편인"
           ElseIf other = 오행계 Then
               월의심천_2 = "정인"
           End If
       Case 을:
           If other = 오행갑 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행을 Then
               월의심천_2 = "비견"
           ElseIf other = 오행병 Then
               월의심천_2 = "상관"
           ElseIf other = 오행정 Then
               월의심천_2 = "식신"
           ElseIf other = 오행무 Then
               월의심천_2 = "정재"
           ElseIf other = 오행기 Then
               월의심천_2 = "편재"
           ElseIf other = 오행경 Then
               월의심천_2 = "정관"
           ElseIf other = 오행신 Then
               월의심천_2 = "편관"
           ElseIf other = 오행임 Then
               월의심천_2 = "정인"
           ElseIf other = 오행계 Then
               월의심천_2 = "편인"
           End If
       Case 병:
           If other = 오행갑 Then
               월의심천_2 = "편인"
           ElseIf other = 오행을 Then
               월의심천_2 = "정인"
           ElseIf other = 오행병 Then
               월의심천_2 = "비견"
           ElseIf other = 오행정 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행무 Then
               월의심천_2 = "식신"
           ElseIf other = 오행기 Then
               월의심천_2 = "상관"
           ElseIf other = 오행경 Then
               월의심천_2 = "편재"
           ElseIf other = 오행신 Then
               월의심천_2 = "정재"
           ElseIf other = 오행임 Then
               월의심천_2 = "편관"
           ElseIf other = 오행계 Then
               월의심천_2 = "정관"
           End If
       Case 정:
           If other = 오행갑 Then
               월의심천_2 = "정인"
           ElseIf other = 오행을 Then
               월의심천_2 = "편인"
           ElseIf other = 오행병 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행정 Then
               월의심천_2 = "비견"
           ElseIf other = 오행무 Then
               월의심천_2 = "상관"
           ElseIf other = 오행기 Then
               월의심천_2 = "식신"
           ElseIf other = 오행경 Then
               월의심천_2 = "정재"
           ElseIf other = 오행신 Then
               월의심천_2 = "편재"
           ElseIf other = 오행임 Then
               월의심천_2 = "정관"
           ElseIf other = 오행계 Then
               월의심천_2 = "편관"
           End If
       Case 무:
           If other = 오행갑 Then
               월의심천_2 = "편관"
           ElseIf other = 오행을 Then
               월의심천_2 = "정관"
           ElseIf other = 오행병 Then
               월의심천_2 = "편인"
           ElseIf other = 오행정 Then
               월의심천_2 = "정인"
           ElseIf other = 오행무 Then
               월의심천_2 = "비견"
           ElseIf other = 오행기 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행경 Then
               월의심천_2 = "식신"
           ElseIf other = 오행신 Then
               월의심천_2 = "상관"
           ElseIf other = 오행임 Then
               월의심천_2 = "편재"
           ElseIf other = 오행계 Then
               월의심천_2 = "정재"
           End If
       Case 기:
           If other = 오행갑 Then
               월의심천_2 = "정관"
           ElseIf other = 오행을 Then
               월의심천_2 = "편관"
           ElseIf other = 오행병 Then
               월의심천_2 = "정인"
           ElseIf other = 오행정 Then
               월의심천_2 = "편인"
           ElseIf other = 오행무 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행기 Then
               월의심천_2 = "비견"
           ElseIf other = 오행경 Then
               월의심천_2 = "상관"
           ElseIf other = 오행신 Then
               월의심천_2 = "식신"
           ElseIf other = 오행임 Then
               월의심천_2 = "정재"
           ElseIf other = 오행계 Then
               월의심천_2 = "편재"
           End If
       Case 경:
           If other = 오행갑 Then
               월의심천_2 = "편재"
           ElseIf other = 오행을 Then
               월의심천_2 = "정재"
           ElseIf other = 오행병 Then
               월의심천_2 = "편관"
           ElseIf other = 오행정 Then
               월의심천_2 = "정관"
           ElseIf other = 오행무 Then
               월의심천_2 = "편인"
           ElseIf other = 오행기 Then
               월의심천_2 = "정인"
           ElseIf other = 오행경 Then
               월의심천_2 = "비견"
           ElseIf other = 오행신 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행임 Then
               월의심천_2 = "식신"
           ElseIf other = 오행계 Then
               월의심천_2 = "상관"
           End If
       Case 신:
           If other = 오행갑 Then
               월의심천_2 = "정재"
           ElseIf other = 오행을 Then
               월의심천_2 = "편재"
           ElseIf other = 오행병 Then
               월의심천_2 = "정관"
           ElseIf other = 오행정 Then
               월의심천_2 = "편관"
           ElseIf other = 오행무 Then
               월의심천_2 = "정인"
           ElseIf other = 오행기 Then
               월의심천_2 = "편인"
           ElseIf other = 오행경 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행신 Then
               월의심천_2 = "비견"
           ElseIf other = 오행임 Then
               월의심천_2 = "상관"
           ElseIf other = 오행계 Then
               월의심천_2 = "식신"
           End If
       Case 임:
           If other = 오행갑 Then
               월의심천_2 = "식신"
           ElseIf other = 오행을 Then
               월의심천_2 = "상관"
           ElseIf other = 오행병 Then
               월의심천_2 = "편재"
           ElseIf other = 오행정 Then
               월의심천_2 = "정재"
           ElseIf other = 오행무 Then
               월의심천_2 = "편관"
           ElseIf other = 오행기 Then
               월의심천_2 = "정관"
           ElseIf other = 오행경 Then
               월의심천_2 = "편인"
           ElseIf other = 오행신 Then
               월의심천_2 = "정인"
           ElseIf other = 오행임 Then
               월의심천_2 = "비견"
           ElseIf other = 오행계 Then
               월의심천_2 = "비겁"
           End If
       Case 계:
           If other = 오행갑 Then
               월의심천_2 = "상관"
           ElseIf other = 오행을 Then
               월의심천_2 = "식신"
           ElseIf other = 오행병 Then
               월의심천_2 = "정재"
           ElseIf other = 오행정 Then
               월의심천_2 = "편재"
           ElseIf other = 오행무 Then
               월의심천_2 = "정관"
           ElseIf other = 오행기 Then
               월의심천_2 = "편관"
           ElseIf other = 오행경 Then
               월의심천_2 = "정인"
           ElseIf other = 오행신 Then
               월의심천_2 = "편인"
           ElseIf other = 오행임 Then
               월의심천_2 = "비겁"
           ElseIf other = 오행계 Then
               월의심천_2 = "비견"
           End If
           
End Select
End Function




' 년주 기준
Function UnDir(ByVal rgan As Integer, ByVal bSex As Boolean) As Boolean
    
    Select Case rgan
        Case 갑, 병, 무, 경, 임
            If bSex Then
                UnDir = True
            Else: UnDir = False
            End If
        Case 을, 정, 기, 신, 계
            If bSex Then
                UnDir = False
            Else: UnDir = True
            End If
    End Select

End Function
'월의 심천
Function jIJANGGAN(ByVal ref As Integer, ByVal Time As Long, sG_1 As String, sG_2 As String, sG_3 As String) As Integer

If ref = 자 Or ref = 묘 Or ref = 유 Then
      If (Time < (10 * 24 + 1) * 60 And ref = 자) Or Time < (10 * 24 + 3) * 60 Then
             jIJANGGAN = 1
      Else
             jIJANGGAN = 3
      End If
ElseIf ref = 축 Or ref = 진 Or ref = 미 Or ref = 술 Then
      If Time < (9 * 24 + 3) * 60 Then
             jIJANGGAN = 1
      ElseIf Time < (12 * 24 + 1) * 60 Then
             jIJANGGAN = 2
      Else
             jIJANGGAN = 3
      End If
ElseIf ref = 인 Or ref = 사 Or ref = 지지신 Or ref = 해 Then
      If Time < (7 * 24 + 2) * 60 Then
             jIJANGGAN = 1
      ElseIf (Time < (14 * 24 + 2) * 60 And (ref = 인 Or ref = 지지신)) Or _
             (Time < (14 * 24 + 1) * 60 And ref = 해) Or _
             (Time < (14 * 24 + 3) * 60 And ref = 기) Then
             jIJANGGAN = 2
      Else
             jIJANGGAN = 3
      End If
Else
      If ref = 오 And (Time < (10 * 24 + 0) * 60) Then
             jIJANGGAN = 1
      ElseIf Time < (20 * 24 + 1) * 60 Then
             jIJANGGAN = 2
      Else
             jIJANGGAN = 3
      End If
End If
      
      
Select Case (ref)
       Case 자:
            sG_1 = gan(8)  '   "임"
            sG_2 = "-"
            sG_3 = gan(9)   '  "계"
       Case 축:
            sG_1 = gan(9)   '  "계"
            sG_2 = gan(7)   '  "신"
            sG_3 = gan(5)   '  "기"
       Case 인:
            sG_1 = gan(4)   '  "무"
            sG_2 = gan(2)   '  "병"
            sG_3 = gan(0)   '  "갑"
       Case 묘:
            sG_1 = gan(0)   '  "갑"
            sG_2 = "-"
            sG_3 = gan(1)   '  "을"
       Case 진:
            sG_1 = gan(1)   '  "을"
            sG_2 = gan(9)   '  "계"
            sG_3 = gan(4)  '   "무"
       Case 사:
            sG_1 = gan(4)   '  "무"
            sG_2 = gan(6)   '  "경"
            sG_3 = gan(2)   '  "병"
       Case 오:
            sG_1 = gan(2)   '  "병"
            sG_2 = gan(5)   '  "기"
            sG_3 = gan(3)   '  "정"
       Case 미:
            sG_1 = gan(3)   '  "정"
            sG_2 = gan(1)   '  "을"
            sG_3 = gan(5)   '  "기"
       Case 지지신:
            sG_1 = gan(4)   '  "무"
            sG_2 = gan(8)   '  "임"
            sG_3 = gan(6)   '  "경"
       Case 유:
            sG_1 = gan(6)   '  "경"
            sG_2 = "-"
            sG_3 = gan(7)   '  "신"
       Case 술:
            sG_1 = gan(7)   '  "신"
            sG_2 = gan(3)   '  "정"
            sG_3 = gan(4)   '  "무"
       Case 해:
            sG_1 = gan(4)   '  "무"
            sG_2 = gan(0)   '  "갑"
            sG_3 = gan(9)   '  "임"
            
End Select

End Function

Public Sub GongMang(ByVal iGan As Integer, ByVal iji As Integer)
Dim X, z1, temp As Integer
If iGan < 0 Then Exit Sub

temp = iGan
X = 9 - iGan

z1 = iji + X

If z1 = 11 Then z1 = -1
If z1 > 11 Then z1 = z1 - 11

gGongMang(0) = z1 + 1


If gGongMang(0) >= 11 Then
    gGongMang(1) = 0
Else
    gGongMang(1) = gGongMang(0) + 1
End If

End Sub

Function YangIn(ByVal iGan As Integer) As String
 Select Case (iGan)
        Case 갑:
               YangIn = ji(3)     '    "묘"
        Case 을:
               YangIn = ji(4)     '    "진"
        Case 병:
               YangIn = ji(6)     '    "오"
        Case 정:
               YangIn = ji(7)    '    "미"
        Case 무:
               YangIn = ji(6)     '    "오"
        Case 기:
               YangIn = ji(7)     '    "미"
        Case 경:
               YangIn = ji(9)     '    "유"
        Case 신:
               YangIn = ji(10)     '    "술"
        Case 임:
               YangIn = ji(0)     '    "자"
        Case 계:
               YangIn = ji(1)     '    축"
End Select

End Function

Function WonJin(ByVal iGan As Integer, ByVal bSex As Boolean) As String

If bSex Then
      Select Case (iGan)
               Case 자:    WonJin = ji(7)     '    "미"
               Case 축:    WonJin = ji(6)     '    "오"
               Case 인:    WonJin = ji(9)     '    "유"
               Case 묘:    WonJin = ji(8)     '    "신"
               Case 진:    WonJin = ji(11)     '    "해"
               Case 사:    WonJin = ji(10)     '    "술"
               Case 오:    WonJin = ji(1)     '    "축"
               Case 미:    WonJin = ji(0)     '    "자"
               Case 지지신:    WonJin = ji(3)     '    "묘"
               Case 유:    WonJin = ji(2)     '    "인"
               Case 술:    WonJin = ji(5)     '    "사"
               Case 해:    WonJin = ji(4)     '    "진"
      End Select
Else
      Select Case (iGan)
               Case 자:    WonJin = ji(5)     '    "사"
               Case 축:    WonJin = ji(8)     '    "신"
               Case 인:    WonJin = ji(7)     '    "미"
               Case 묘:    WonJin = ji(10)     '    "술"
               Case 진:    WonJin = ji(9)     '    "유"
               Case 사:    WonJin = ji(0)     '    "자"
               Case 오:    WonJin = ji(11)     '    "해"
               Case 미:    WonJin = ji(2)     '    "인"
               Case 지지신:    WonJin = ji(1)     '    "축"
               Case 유:    WonJin = ji(4)     '    "진"
               Case 술:    WonJin = ji(3)     '    "묘"
               Case 해:    WonJin = ji(6)     '    "오"
      End Select
End If

End Function

Function MuyngGoong(ByVal Time As Integer, ByVal Moon As Integer) As String
Select Case (Time)
         Case 자:
              If Moon = 자 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 축 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 인 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 묘 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 진 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 사 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 오 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 미 Then MuyngGoong = ji(10)    '     "술"
              If Moon = 지지신 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 유 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 술 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 해 Then MuyngGoong = ji(6)     '    "오"
         Case 축:
              If Moon = 자 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 축 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 인 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 묘 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 진 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 사 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 오 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 미 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 지지신 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 유 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 술 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 해 Then MuyngGoong = ji(5)     '    "사"
        Case 인:
              If Moon = 자 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 축 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 인 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 묘 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 진 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 사 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 오 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 미 Then MuyngGoong = ji(8)    '     "신"
              If Moon = 지지신 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 유 Then MuyngGoong = ji(6)    '     "오"
              If Moon = 술 Then MuyngGoong = ji(5)    '     "사"
              If Moon = 해 Then MuyngGoong = ji(4)     '    "진"
        Case 묘:
              If Moon = 자 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 축 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 인 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 묘 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 진 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 사 Then MuyngGoong = ji(9)    '     "유"
              If Moon = 오 Then MuyngGoong = ji(8)    '     "신"
              If Moon = 미 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 지지신 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 유 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 술 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 해 Then MuyngGoong = ji(3)     '    "묘"
        Case 진:
              If Moon = 자 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 축 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 인 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 묘 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 진 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 사 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 오 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 미 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 지지신 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 유 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 술 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 해 Then MuyngGoong = ji(2)     '    "인"
        Case 사:
              If Moon = 자 Then MuyngGoong = ji(0)     '    "ji(3)     '    자"
              If Moon = 축 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 인 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 묘 Then MuyngGoong = ji(9)    '     "유"
              If Moon = 진 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 사 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 오 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 미 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 지지신 Then MuyngGoong = ji(4)    '     "진"
              If Moon = 유 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 술 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 해 Then MuyngGoong = ji(1)     '    "축"
        Case 오:
              If Moon = 자 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 축 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 인 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 묘 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 진 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 사 Then MuyngGoong = ji(6)    '     "오"
              If Moon = 오 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 미 Then MuyngGoong = ji(4)    '     "진"
              If Moon = 지지신 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 유 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 술 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 해 Then MuyngGoong = ji(0)     '    "자"
        Case 미:
              If Moon = 자 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 축 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 인 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 묘 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 진 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 사 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 오 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 미 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 지지신 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 유 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 술 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 해 Then MuyngGoong = ji(11)     '    "해"
        Case 지지신:
              If Moon = 자 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 축 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 인 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 묘 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 진 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 사 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 오 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 미 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 지지신 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 유 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 술 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 해 Then MuyngGoong = ji(10)     '    "술"
        Case 유:
              If Moon = 자 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 축 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 인 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 묘 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 진 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 사 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 오 Then MuyngGoong = ji(2)     '    "ji(3)     '    인"
              If Moon = 미 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 지지신 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 유 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 술 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 해 Then MuyngGoong = ji(9)     '    "유"
        Case 술:
              If Moon = 자 Then MuyngGoong = ji(7)     '    "미"
              If Moon = 축 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 인 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 묘 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 진 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 사 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 오 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 미 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 지지신 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 유 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 술 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 해 Then MuyngGoong = ji(8)     '    "신"
        Case 해:
              If Moon = 자 Then MuyngGoong = ji(6)     '    "오"
              If Moon = 축 Then MuyngGoong = ji(5)     '    "사"
              If Moon = 인 Then MuyngGoong = ji(4)     '    "진"
              If Moon = 묘 Then MuyngGoong = ji(3)     '    "묘"
              If Moon = 진 Then MuyngGoong = ji(2)     '    "인"
              If Moon = 사 Then MuyngGoong = ji(1)     '    "축"
              If Moon = 오 Then MuyngGoong = ji(0)     '    "자"
              If Moon = 미 Then MuyngGoong = ji(11)     '    "해"
              If Moon = 지지신 Then MuyngGoong = ji(10)     '    "술"
              If Moon = 유 Then MuyngGoong = ji(9)     '    "유"
              If Moon = 술 Then MuyngGoong = ji(8)     '    "신"
              If Moon = 해 Then MuyngGoong = ji(7)     '    "미"
End Select
              
 
End Function
