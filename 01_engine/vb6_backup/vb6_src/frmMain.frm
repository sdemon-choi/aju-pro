VERSION 5.00
Object = "{1AA0737F-0909-4E9F-B46F-A5692DC6E036}#1.0#0"; "PButton.ocx"
Begin VB.Form frmMain 
   Caption         =   "Saju"
   ClientHeight    =   11520
   ClientLeft      =   60
   ClientTop       =   345
   ClientWidth     =   15360
   LinkTopic       =   "Form1"
   Picture         =   "frmMain.frx":0000
   ScaleHeight     =   11520
   ScaleWidth      =   15360
   StartUpPosition =   3  'Windows 기본값
   Begin PBUTTONLib.PButton butCommand 
      Height          =   495
      Index           =   0
      Left            =   120
      TabIndex        =   1
      Top             =   240
      Width           =   1695
      _Version        =   65536
      _ExtentX        =   2990
      _ExtentY        =   873
      _StockProps     =   70
      Caption         =   "만 세 력"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "굴림"
         Size            =   9
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
   End
   Begin VB.Label Label1 
      BackColor       =   &H00E0E0E0&
      Height          =   11535
      Left            =   0
      TabIndex        =   0
      Top             =   0
      Width           =   2055
   End
End
Attribute VB_Name = "frmMain"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = False
Option Explicit

Private Sub butCommand_Click(Index As Integer)
    frmCalendar.Show 1
End Sub

Private Sub Form_Load()
    Call DefaultSet
End Sub


