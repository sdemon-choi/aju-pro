VERSION 5.00
Object = "{6A515BA3-EADD-11D5-B89C-0050DA912BCB}#1.0#0"; "PLabel.ocx"
Object = "{1AA0737F-0909-4E9F-B46F-A5692DC6E036}#1.0#0"; "PButton.ocx"
Begin VB.Form frmSaju 
   BorderStyle     =   1  '´ÜÀÏ °íÁ¤
   Caption         =   "»çÁÖ ¿ø±¹"
   ClientHeight    =   10575
   ClientLeft      =   45
   ClientTop       =   330
   ClientWidth     =   12345
   LinkTopic       =   "Form1"
   LockControls    =   -1  'True
   MaxButton       =   0   'False
   MinButton       =   0   'False
   Picture         =   "frmSaju.frx":0000
   ScaleHeight     =   10575
   ScaleWidth      =   12345
   StartUpPosition =   3  'Windows ±âº»°ª
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   7
      Left            =   2280
      TabIndex        =   338
      Top             =   9840
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   7
      Left            =   2280
      TabIndex        =   339
      Top             =   10170
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   6
      Left            =   2280
      TabIndex        =   336
      Top             =   9120
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   6
      Left            =   2280
      TabIndex        =   337
      Top             =   9450
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   5
      Left            =   2280
      TabIndex        =   334
      Top             =   8400
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   5
      Left            =   2280
      TabIndex        =   335
      Top             =   8730
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.25
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   4
      Left            =   2280
      TabIndex        =   332
      Top             =   7680
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   4
      Left            =   2280
      TabIndex        =   333
      Top             =   8010
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   3
      Left            =   2280
      TabIndex        =   330
      Top             =   6960
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   3
      Left            =   2280
      TabIndex        =   331
      Top             =   7290
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   2
      Left            =   2280
      TabIndex        =   328
      Top             =   6240
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   2
      Left            =   2280
      TabIndex        =   329
      Top             =   6570
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   1
      Left            =   2280
      TabIndex        =   326
      Top             =   5520
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   1
      Left            =   2280
      TabIndex        =   327
      Top             =   5850
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12sin 
      Height          =   345
      Index           =   0
      Left            =   2280
      TabIndex        =   325
      Top             =   5130
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblBic12 
      Height          =   345
      Index           =   0
      Left            =   2280
      TabIndex        =   324
      Top             =   4800
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin VB.TextBox Text1 
      Alignment       =   2  '°¡¿îµ¥ ¸ÂÃã
      Appearance      =   0  'Æò¸é
      BeginProperty Font 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      Height          =   375
      Left            =   1200
      TabIndex        =   323
      Text            =   "È«±æµ¿"
      Top             =   0
      Width           =   1335
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   0
      Left            =   2880
      TabIndex        =   126
      Top             =   4800
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 10"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   0
      Left            =   75
      TabIndex        =   0
      Top             =   1095
      Width           =   555
      _Version        =   65536
      _ExtentX        =   979
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "³âÁÖ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   1
      Left            =   75
      TabIndex        =   1
      Top             =   1845
      Width           =   555
      _Version        =   65536
      _ExtentX        =   979
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¿ùÁÖ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   2
      Left            =   75
      TabIndex        =   2
      Top             =   2595
      Width           =   555
      _Version        =   65536
      _ExtentX        =   979
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÀÏÁÖ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   3
      Left            =   75
      TabIndex        =   3
      Top             =   3345
      Width           =   555
      _Version        =   65536
      _ExtentX        =   979
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "½ÃÁÖ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblGan 
      Height          =   345
      Index           =   0
      Left            =   645
      TabIndex        =   4
      Top             =   1095
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©  Åä+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.65
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblGan 
      Height          =   345
      Index           =   1
      Left            =   645
      TabIndex        =   5
      Top             =   1845
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©  Åä+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblGan 
      Height          =   345
      Index           =   2
      Left            =   645
      TabIndex        =   6
      Top             =   2595
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©  Åä+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12632319
   End
   Begin PLABELLib.PLabel lblGan 
      Height          =   345
      Index           =   3
      Left            =   645
      TabIndex        =   7
      Top             =   3345
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©  Åä+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   4
      Left            =   600
      TabIndex        =   8
      Top             =   735
      Width           =   1050
      _Version        =   65536
      _ExtentX        =   1852
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãµ°£"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   5
      Left            =   1650
      TabIndex        =   9
      Top             =   735
      Width           =   1050
      _Version        =   65536
      _ExtentX        =   1852
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÁöÁö"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblJi 
      Height          =   345
      Index           =   0
      Left            =   1680
      TabIndex        =   10
      Top             =   1095
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÀÚ  ¼ö+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.65
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblJi 
      Height          =   345
      Index           =   1
      Left            =   1680
      TabIndex        =   11
      Top             =   1845
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÀÚ  ¼ö+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblJi 
      Height          =   345
      Index           =   2
      Left            =   1680
      TabIndex        =   12
      Top             =   2595
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÀÚ  ¼ö+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblJi 
      Height          =   345
      Index           =   3
      Left            =   1680
      TabIndex        =   13
      Top             =   3345
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÀÚ  ¼ö+"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblDongGan 
      Height          =   345
      Index           =   0
      Left            =   645
      TabIndex        =   14
      Top             =   1470
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongGan 
      Height          =   345
      Index           =   1
      Left            =   645
      TabIndex        =   15
      Top             =   2220
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongGan 
      Height          =   345
      Index           =   2
      Left            =   645
      TabIndex        =   16
      Top             =   2970
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongGan 
      Height          =   345
      Index           =   3
      Left            =   645
      TabIndex        =   17
      Top             =   3705
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   6
      Left            =   2715
      TabIndex        =   18
      Top             =   735
      Width           =   1515
      _Version        =   65536
      _ExtentX        =   2681
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÁöÀå°£"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearD 
      Height          =   345
      Index           =   0
      Left            =   2760
      TabIndex        =   19
      Top             =   1095
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.65
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblyearD 
      Height          =   345
      Index           =   1
      Left            =   3240
      TabIndex        =   20
      Top             =   1095
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.65
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16761024
   End
   Begin PLABELLib.PLabel lblyearD 
      Height          =   345
      Index           =   2
      Left            =   3720
      TabIndex        =   21
      Top             =   1095
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.65
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthD 
      Height          =   345
      Index           =   0
      Left            =   2760
      TabIndex        =   22
      Top             =   1845
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthD 
      Height          =   345
      Index           =   1
      Left            =   3240
      TabIndex        =   23
      Top             =   1845
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthD 
      Height          =   345
      Index           =   2
      Left            =   3720
      TabIndex        =   24
      Top             =   1845
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lbldayD 
      Height          =   345
      Index           =   0
      Left            =   2760
      TabIndex        =   25
      Top             =   2595
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lbldayD 
      Height          =   345
      Index           =   1
      Left            =   3240
      TabIndex        =   26
      Top             =   2595
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lbldayD 
      Height          =   345
      Index           =   2
      Left            =   3720
      TabIndex        =   27
      Top             =   2595
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeD 
      Height          =   345
      Index           =   0
      Left            =   2760
      TabIndex        =   28
      Top             =   3345
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeD 
      Height          =   345
      Index           =   1
      Left            =   3240
      TabIndex        =   29
      Top             =   3345
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeD 
      Height          =   345
      Index           =   2
      Left            =   3720
      TabIndex        =   30
      Top             =   3345
      Width           =   495
      _Version        =   65536
      _ExtentX        =   873
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDongJi 
      Height          =   345
      Index           =   0
      Left            =   3000
      TabIndex        =   31
      Top             =   1470
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongJi 
      Height          =   345
      Index           =   1
      Left            =   3000
      TabIndex        =   32
      Top             =   2220
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongJi 
      Height          =   345
      Index           =   2
      Left            =   3000
      TabIndex        =   33
      Top             =   2970
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblDongJi 
      Height          =   345
      Index           =   3
      Left            =   3000
      TabIndex        =   34
      Top             =   3705
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   7
      Left            =   4200
      TabIndex        =   35
      Top             =   735
      Width           =   1215
      _Version        =   65536
      _ExtentX        =   2143
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "12 ¿î/½Å»ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lbl12 
      Height          =   345
      Index           =   0
      Left            =   4275
      TabIndex        =   36
      Top             =   1095
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.51
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lbl12 
      Height          =   345
      Index           =   1
      Left            =   4275
      TabIndex        =   37
      Top             =   1845
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lbl12 
      Height          =   345
      Index           =   2
      Left            =   4275
      TabIndex        =   38
      Top             =   2595
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lbl12 
      Height          =   345
      Index           =   3
      Left            =   4275
      TabIndex        =   39
      Top             =   3345
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆíÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   8
      Left            =   5400
      TabIndex        =   40
      Top             =   735
      Width           =   3015
      _Version        =   65536
      _ExtentX        =   5318
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "½Å »ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsinsal 
      Height          =   705
      Index           =   0
      Left            =   5400
      TabIndex        =   41
      Top             =   1095
      Width           =   3015
      _Version        =   65536
      _ExtentX        =   5318
      _ExtentY        =   1244
      _StockProps     =   70
      Caption         =   "¿ª¸¶"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.51
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblsinsal 
      Height          =   690
      Index           =   1
      Left            =   5400
      TabIndex        =   42
      Top             =   1845
      Width           =   3015
      _Version        =   65536
      _ExtentX        =   5318
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "¿ª¸¶"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblsinsal 
      Height          =   705
      Index           =   2
      Left            =   5400
      TabIndex        =   43
      Top             =   2595
      Width           =   3015
      _Version        =   65536
      _ExtentX        =   5318
      _ExtentY        =   1244
      _StockProps     =   70
      Caption         =   "¿ª¸¶"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblsinsal 
      Height          =   705
      Index           =   3
      Left            =   5400
      TabIndex        =   44
      Top             =   3345
      Width           =   3015
      _Version        =   65536
      _ExtentX        =   5318
      _ExtentY        =   1244
      _StockProps     =   70
      Caption         =   "¿ª¸¶"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   9
      Left            =   8520
      TabIndex        =   45
      Top             =   735
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇÕ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearHCP 
      Height          =   345
      Index           =   0
      Left            =   8520
      TabIndex        =   46
      Top             =   1335
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇÕ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthHCP 
      Height          =   345
      Index           =   0
      Left            =   8520
      TabIndex        =   47
      Top             =   2055
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇÕ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDayHCP 
      Height          =   345
      Index           =   0
      Left            =   8520
      TabIndex        =   48
      Top             =   2775
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇÕ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeHCP 
      Height          =   345
      Index           =   0
      Left            =   8520
      TabIndex        =   49
      Top             =   3495
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇÕ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   10
      Left            =   8820
      TabIndex        =   50
      Top             =   735
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãæ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearHCP 
      Height          =   345
      Index           =   1
      Left            =   8820
      TabIndex        =   51
      Top             =   1335
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãæ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthHCP 
      Height          =   345
      Index           =   1
      Left            =   8820
      TabIndex        =   52
      Top             =   2055
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãæ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDayHCP 
      Height          =   345
      Index           =   1
      Left            =   8820
      TabIndex        =   53
      Top             =   2775
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãæ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeHCP 
      Height          =   345
      Index           =   1
      Left            =   8820
      TabIndex        =   54
      Top             =   3495
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Ãæ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   11
      Left            =   9120
      TabIndex        =   55
      Top             =   735
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearHCP 
      Height          =   345
      Index           =   2
      Left            =   9120
      TabIndex        =   56
      Top             =   1335
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthHCP 
      Height          =   345
      Index           =   2
      Left            =   9120
      TabIndex        =   57
      Top             =   2055
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDayHCP 
      Height          =   345
      Index           =   2
      Left            =   9120
      TabIndex        =   58
      Top             =   2775
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeHCP 
      Height          =   345
      Index           =   2
      Left            =   9120
      TabIndex        =   59
      Top             =   3495
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÆÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   12
      Left            =   9420
      TabIndex        =   60
      Top             =   735
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Çü"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearHCP 
      Height          =   345
      Index           =   3
      Left            =   9420
      TabIndex        =   61
      Top             =   1335
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Çü"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthHCP 
      Height          =   345
      Index           =   3
      Left            =   9420
      TabIndex        =   62
      Top             =   2055
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Çü"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDayHCP 
      Height          =   345
      Index           =   3
      Left            =   9420
      TabIndex        =   63
      Top             =   2775
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Çü"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeHCP 
      Height          =   345
      Index           =   3
      Left            =   9420
      TabIndex        =   64
      Top             =   3495
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "Çü"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   13
      Left            =   9720
      TabIndex        =   65
      Top             =   735
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblyearHCP 
      Height          =   345
      Index           =   4
      Left            =   9720
      TabIndex        =   66
      Top             =   1335
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblMonthHCP 
      Height          =   345
      Index           =   4
      Left            =   9720
      TabIndex        =   67
      Top             =   2055
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblDayHCP 
      Height          =   345
      Index           =   4
      Left            =   9720
      TabIndex        =   68
      Top             =   2775
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel lblTimeHCP 
      Height          =   345
      Index           =   4
      Left            =   9720
      TabIndex        =   69
      Top             =   3495
      Width           =   300
      _Version        =   65536
      _ExtentX        =   529
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   14
      Left            =   10200
      TabIndex        =   70
      Top             =   735
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°ø ¸Á"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   10.5
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   15
      Left            =   10200
      TabIndex        =   71
      Top             =   1125
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¾ç ÀÎ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   16
      Left            =   10200
      TabIndex        =   72
      Top             =   1515
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¿ø Áø"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   17
      Left            =   10200
      TabIndex        =   73
      Top             =   1905
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¸í ±Ã"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   18
      Left            =   10200
      TabIndex        =   74
      Top             =   2280
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "Á¶ ÈÄ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblGongMang 
      Height          =   345
      Left            =   11160
      TabIndex        =   75
      Top             =   735
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¼ú , ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lblYangIn 
      Height          =   345
      Left            =   11160
      TabIndex        =   76
      Top             =   1125
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¼ú"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lblWonJin 
      Height          =   345
      Left            =   11160
      TabIndex        =   77
      Top             =   1515
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¼ú , ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lblMGoong 
      Height          =   345
      Left            =   11160
      TabIndex        =   78
      Top             =   1905
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¼ú , ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lblJoYoo 
      Height          =   345
      Left            =   11160
      TabIndex        =   79
      Top             =   2295
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "¼ú , ÇØ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   19
      Left            =   10320
      TabIndex        =   80
      Top             =   2775
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "ÙÊ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   20
      Left            =   10680
      TabIndex        =   81
      Top             =   2775
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "ûý"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   21
      Left            =   11040
      TabIndex        =   82
      Top             =   2775
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "÷Ï"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   22
      Left            =   11400
      TabIndex        =   83
      Top             =   2775
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "ÐÝ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   375
      Index           =   23
      Left            =   11760
      TabIndex        =   84
      Top             =   2760
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   661
      _StockProps     =   70
      Caption         =   "â©"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   0
      Left            =   10320
      TabIndex        =   85
      Top             =   3165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   1
      Left            =   10680
      TabIndex        =   86
      Top             =   3165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   2
      Left            =   11040
      TabIndex        =   87
      Top             =   3165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   3
      Left            =   11400
      TabIndex        =   88
      Top             =   3165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   4
      Left            =   11760
      TabIndex        =   89
      Top             =   3165
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   5
      Left            =   10320
      TabIndex        =   90
      Top             =   3495
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   6
      Left            =   10680
      TabIndex        =   91
      Top             =   3495
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   7
      Left            =   11040
      TabIndex        =   92
      Top             =   3495
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   8
      Left            =   11400
      TabIndex        =   93
      Top             =   3495
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblOH 
      Height          =   330
      Index           =   9
      Left            =   11760
      TabIndex        =   94
      Top             =   3495
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   405
      Index           =   24
      Left            =   5160
      TabIndex        =   95
      Top             =   0
      Width           =   1215
      _Version        =   65536
      _ExtentX        =   2143
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¿ùÀÇ½ÉÃµ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblw 
      Height          =   405
      Index           =   0
      Left            =   6360
      TabIndex        =   96
      Top             =   0
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "ÃÊ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblw 
      Height          =   405
      Index           =   1
      Left            =   6720
      TabIndex        =   97
      Top             =   0
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "Áß"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblw 
      Height          =   405
      Index           =   2
      Left            =   7080
      TabIndex        =   98
      Top             =   0
      Width           =   375
      _Version        =   65536
      _ExtentX        =   661
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¸»"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblSex 
      Height          =   405
      Index           =   0
      Left            =   9120
      TabIndex        =   99
      Top             =   0
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "³²ÀÚ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   16711935
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblSex 
      Height          =   405
      Index           =   1
      Left            =   9840
      TabIndex        =   100
      Top             =   0
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¿©ÀÚ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblUnDir 
      Height          =   405
      Index           =   0
      Left            =   7560
      TabIndex        =   101
      Top             =   0
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¼ø¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblUnDir 
      Height          =   405
      Index           =   1
      Left            =   8280
      TabIndex        =   102
      Top             =   0
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¿ª¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   405
      Index           =   32
      Left            =   10680
      TabIndex        =   103
      Top             =   0
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "´ë¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicOld 
      Height          =   330
      Left            =   11520
      TabIndex        =   104
      Top             =   40
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   582
      _StockProps     =   70
      Caption         =   "0"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   400
      Index           =   33
      Left            =   10
      TabIndex        =   105
      Top             =   0
      Width           =   975
      _Version        =   65536
      _ExtentX        =   1720
      _ExtentY        =   706
      _StockProps     =   70
      Caption         =   "¼º¸í"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.64
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   34
      Left            =   0
      TabIndex        =   106
      Top             =   4140
      Width           =   3615
      _Version        =   65536
      _ExtentX        =   6376
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "´ë    ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   35
      Left            =   3615
      TabIndex        =   107
      Top             =   4140
      Width           =   8640
      _Version        =   65536
      _ExtentX        =   15240
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "³â                             ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   36
      Left            =   0
      TabIndex        =   108
      Top             =   4440
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "±¸ºÐ"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   37
      Left            =   720
      TabIndex        =   109
      Top             =   4440
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "°£Áö"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   38
      Left            =   1440
      TabIndex        =   110
      Top             =   4440
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "Åëº¯¼º"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   39
      Left            =   2280
      TabIndex        =   111
      Top             =   4440
      Width           =   615
      _Version        =   65536
      _ExtentX        =   1085
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "12¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   345
      Index           =   40
      Left            =   2880
      TabIndex        =   112
      Top             =   4440
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   617
      _StockProps     =   70
      Caption         =   "±â°£"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.89
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   0
      Left            =   3615
      TabIndex        =   113
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "0 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   1
      Left            =   4485
      TabIndex        =   114
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "1 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   2
      Left            =   5340
      TabIndex        =   115
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "2 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   3
      Left            =   6210
      TabIndex        =   116
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "3 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   4
      Left            =   7065
      TabIndex        =   117
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "4 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   5
      Left            =   7935
      TabIndex        =   118
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "5 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   6
      Left            =   8805
      TabIndex        =   119
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "6 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   7
      Left            =   9660
      TabIndex        =   120
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "7 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.76
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   8
      Left            =   10530
      TabIndex        =   121
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "8 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblsOld 
      Height          =   345
      Index           =   9
      Left            =   11385
      TabIndex        =   122
      Top             =   4440
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "9 ¼¼"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   9.75
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   51
      Left            =   0
      TabIndex        =   123
      Top             =   4800
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "ÀÔ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   0
      Left            =   720
      TabIndex        =   124
      Top             =   4800
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   0
      Left            =   1440
      TabIndex        =   125
      Top             =   4800
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   0
      Left            =   3615
      TabIndex        =   127
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   0
      Left            =   3615
      TabIndex        =   128
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   1
      Left            =   4485
      TabIndex        =   129
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   1
      Left            =   4485
      TabIndex        =   130
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   2
      Left            =   5340
      TabIndex        =   131
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   2
      Left            =   5340
      TabIndex        =   132
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   3
      Left            =   6210
      TabIndex        =   133
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   3
      Left            =   6210
      TabIndex        =   134
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   4
      Left            =   7065
      TabIndex        =   135
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   4
      Left            =   7065
      TabIndex        =   136
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   5
      Left            =   7935
      TabIndex        =   137
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   5
      Left            =   7935
      TabIndex        =   138
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   6
      Left            =   8805
      TabIndex        =   139
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   6
      Left            =   8805
      TabIndex        =   140
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   7
      Left            =   9660
      TabIndex        =   141
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   7
      Left            =   9660
      TabIndex        =   142
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   8
      Left            =   10530
      TabIndex        =   143
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   8
      Left            =   10530
      TabIndex        =   144
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   9
      Left            =   11385
      TabIndex        =   145
      Top             =   4800
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   9
      Left            =   11385
      TabIndex        =   146
      Top             =   5130
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   10
      Left            =   3615
      TabIndex        =   147
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   10
      Left            =   3615
      TabIndex        =   148
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   11
      Left            =   4485
      TabIndex        =   149
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   11
      Left            =   4485
      TabIndex        =   150
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   12
      Left            =   5340
      TabIndex        =   151
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   12
      Left            =   5340
      TabIndex        =   152
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   13
      Left            =   6210
      TabIndex        =   153
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   13
      Left            =   6210
      TabIndex        =   154
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   14
      Left            =   7065
      TabIndex        =   155
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   14
      Left            =   7065
      TabIndex        =   156
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   15
      Left            =   7935
      TabIndex        =   157
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   15
      Left            =   7935
      TabIndex        =   158
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   16
      Left            =   8805
      TabIndex        =   159
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   16
      Left            =   8805
      TabIndex        =   160
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   17
      Left            =   9660
      TabIndex        =   161
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   17
      Left            =   9660
      TabIndex        =   162
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   18
      Left            =   10530
      TabIndex        =   163
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   18
      Left            =   10530
      TabIndex        =   164
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   19
      Left            =   11385
      TabIndex        =   165
      Top             =   5520
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   19
      Left            =   11385
      TabIndex        =   166
      Top             =   5850
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   20
      Left            =   3615
      TabIndex        =   167
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   20
      Left            =   3615
      TabIndex        =   168
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   21
      Left            =   4485
      TabIndex        =   169
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   21
      Left            =   4485
      TabIndex        =   170
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   22
      Left            =   5340
      TabIndex        =   171
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   22
      Left            =   5340
      TabIndex        =   172
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   23
      Left            =   6210
      TabIndex        =   173
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   23
      Left            =   6210
      TabIndex        =   174
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   24
      Left            =   7065
      TabIndex        =   175
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   24
      Left            =   7065
      TabIndex        =   176
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   25
      Left            =   7935
      TabIndex        =   177
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   25
      Left            =   7935
      TabIndex        =   178
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   26
      Left            =   8805
      TabIndex        =   179
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   26
      Left            =   8805
      TabIndex        =   180
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   27
      Left            =   9660
      TabIndex        =   181
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   27
      Left            =   9660
      TabIndex        =   182
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   28
      Left            =   10530
      TabIndex        =   183
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   28
      Left            =   10530
      TabIndex        =   184
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   29
      Left            =   11385
      TabIndex        =   185
      Top             =   6240
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   29
      Left            =   11385
      TabIndex        =   186
      Top             =   6570
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   30
      Left            =   3615
      TabIndex        =   187
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   30
      Left            =   3615
      TabIndex        =   188
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   31
      Left            =   4485
      TabIndex        =   189
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   31
      Left            =   4485
      TabIndex        =   190
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   32
      Left            =   5340
      TabIndex        =   191
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   32
      Left            =   5340
      TabIndex        =   192
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   33
      Left            =   6210
      TabIndex        =   193
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   33
      Left            =   6210
      TabIndex        =   194
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   34
      Left            =   7065
      TabIndex        =   195
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   34
      Left            =   7065
      TabIndex        =   196
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   35
      Left            =   7935
      TabIndex        =   197
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   35
      Left            =   7935
      TabIndex        =   198
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   36
      Left            =   8805
      TabIndex        =   199
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   36
      Left            =   8805
      TabIndex        =   200
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   37
      Left            =   9660
      TabIndex        =   201
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   37
      Left            =   9660
      TabIndex        =   202
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   38
      Left            =   10530
      TabIndex        =   203
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   38
      Left            =   10530
      TabIndex        =   204
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   39
      Left            =   11385
      TabIndex        =   205
      Top             =   6960
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   39
      Left            =   11385
      TabIndex        =   206
      Top             =   7290
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   40
      Left            =   3615
      TabIndex        =   207
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   40
      Left            =   3615
      TabIndex        =   208
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   41
      Left            =   4485
      TabIndex        =   209
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   41
      Left            =   4485
      TabIndex        =   210
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   42
      Left            =   5340
      TabIndex        =   211
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   42
      Left            =   5340
      TabIndex        =   212
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   43
      Left            =   6210
      TabIndex        =   213
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   43
      Left            =   6210
      TabIndex        =   214
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   44
      Left            =   7065
      TabIndex        =   215
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   44
      Left            =   7065
      TabIndex        =   216
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   45
      Left            =   7935
      TabIndex        =   217
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   45
      Left            =   7935
      TabIndex        =   218
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   46
      Left            =   8805
      TabIndex        =   219
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   46
      Left            =   8805
      TabIndex        =   220
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   47
      Left            =   9660
      TabIndex        =   221
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   47
      Left            =   9660
      TabIndex        =   222
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   48
      Left            =   10530
      TabIndex        =   223
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   48
      Left            =   10530
      TabIndex        =   224
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   49
      Left            =   11385
      TabIndex        =   225
      Top             =   7680
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   49
      Left            =   11385
      TabIndex        =   226
      Top             =   8010
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   50
      Left            =   3615
      TabIndex        =   227
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   50
      Left            =   3615
      TabIndex        =   228
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   51
      Left            =   4485
      TabIndex        =   229
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.01
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   51
      Left            =   4485
      TabIndex        =   230
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   52
      Left            =   5340
      TabIndex        =   231
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   52
      Left            =   5340
      TabIndex        =   232
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   53
      Left            =   6210
      TabIndex        =   233
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   53
      Left            =   6210
      TabIndex        =   234
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   54
      Left            =   7065
      TabIndex        =   235
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   54
      Left            =   7065
      TabIndex        =   236
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   55
      Left            =   7935
      TabIndex        =   237
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   55
      Left            =   7935
      TabIndex        =   238
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   56
      Left            =   8805
      TabIndex        =   239
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   56
      Left            =   8805
      TabIndex        =   240
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   57
      Left            =   9660
      TabIndex        =   241
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12.17
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   57
      Left            =   9660
      TabIndex        =   242
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   58
      Left            =   10530
      TabIndex        =   243
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   58
      Left            =   10530
      TabIndex        =   244
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   59
      Left            =   11385
      TabIndex        =   245
      Top             =   8400
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   59
      Left            =   11385
      TabIndex        =   246
      Top             =   8730
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   60
      Left            =   3615
      TabIndex        =   247
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   60
      Left            =   3615
      TabIndex        =   248
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   61
      Left            =   4485
      TabIndex        =   249
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   61
      Left            =   4485
      TabIndex        =   250
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   62
      Left            =   5340
      TabIndex        =   251
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   62
      Left            =   5340
      TabIndex        =   252
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   63
      Left            =   6210
      TabIndex        =   253
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   63
      Left            =   6210
      TabIndex        =   254
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   64
      Left            =   7065
      TabIndex        =   255
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   64
      Left            =   7065
      TabIndex        =   256
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   65
      Left            =   7935
      TabIndex        =   257
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   65
      Left            =   7935
      TabIndex        =   258
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   66
      Left            =   8805
      TabIndex        =   259
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   66
      Left            =   8805
      TabIndex        =   260
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   67
      Left            =   9660
      TabIndex        =   261
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   67
      Left            =   9660
      TabIndex        =   262
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   68
      Left            =   10530
      TabIndex        =   263
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   68
      Left            =   10530
      TabIndex        =   264
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   69
      Left            =   11385
      TabIndex        =   265
      Top             =   9120
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   69
      Left            =   11385
      TabIndex        =   266
      Top             =   9450
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   70
      Left            =   3615
      TabIndex        =   267
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   70
      Left            =   3615
      TabIndex        =   268
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   71
      Left            =   4485
      TabIndex        =   269
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   71
      Left            =   4485
      TabIndex        =   270
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   609
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   72
      Left            =   5340
      TabIndex        =   271
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   72
      Left            =   5340
      TabIndex        =   272
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   73
      Left            =   6210
      TabIndex        =   273
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   73
      Left            =   6210
      TabIndex        =   274
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   74
      Left            =   7065
      TabIndex        =   275
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   74
      Left            =   7065
      TabIndex        =   276
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   75
      Left            =   7935
      TabIndex        =   277
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   75
      Left            =   7935
      TabIndex        =   278
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   76
      Left            =   8805
      TabIndex        =   279
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   76
      Left            =   8805
      TabIndex        =   280
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   77
      Left            =   9660
      TabIndex        =   281
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   77
      Left            =   9660
      TabIndex        =   282
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   78
      Left            =   10530
      TabIndex        =   283
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   78
      Left            =   10530
      TabIndex        =   284
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel lblYearUn 
      Height          =   345
      Index           =   79
      Left            =   11385
      TabIndex        =   285
      Top             =   9840
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   16777215
   End
   Begin PLABELLib.PLabel lblYearDong 
      Height          =   345
      Index           =   79
      Left            =   11385
      TabIndex        =   286
      Top             =   10170
      Width           =   870
      _Version        =   65536
      _ExtentX        =   1524
      _ExtentY        =   617
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   14737632
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   52
      Left            =   0
      TabIndex        =   287
      Top             =   5520
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "1 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   1
      Left            =   720
      TabIndex        =   288
      Top             =   5520
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   1
      Left            =   1440
      TabIndex        =   289
      Top             =   5520
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   1
      Left            =   2880
      TabIndex        =   290
      Top             =   5520
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 11 - 20"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   53
      Left            =   0
      TabIndex        =   291
      Top             =   6240
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "2 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   2
      Left            =   720
      TabIndex        =   292
      Top             =   6240
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   2
      Left            =   1440
      TabIndex        =   293
      Top             =   6240
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   2
      Left            =   2880
      TabIndex        =   294
      Top             =   6240
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   54
      Left            =   0
      TabIndex        =   295
      Top             =   6960
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "3 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   3
      Left            =   720
      TabIndex        =   296
      Top             =   6960
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   3
      Left            =   1440
      TabIndex        =   297
      Top             =   6960
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   3
      Left            =   2880
      TabIndex        =   298
      Top             =   6960
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   55
      Left            =   0
      TabIndex        =   299
      Top             =   7680
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "4 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   4
      Left            =   720
      TabIndex        =   300
      Top             =   7680
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   4
      Left            =   1440
      TabIndex        =   301
      Top             =   7680
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   4
      Left            =   2880
      TabIndex        =   302
      Top             =   7680
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   56
      Left            =   0
      TabIndex        =   303
      Top             =   8400
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "5 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   5
      Left            =   720
      TabIndex        =   304
      Top             =   8400
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   5
      Left            =   1440
      TabIndex        =   305
      Top             =   8400
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   5
      Left            =   2880
      TabIndex        =   306
      Top             =   8400
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   57
      Left            =   0
      TabIndex        =   307
      Top             =   9120
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "6 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   6
      Left            =   720
      TabIndex        =   308
      Top             =   9120
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   6
      Left            =   1440
      TabIndex        =   309
      Top             =   9120
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   6
      Left            =   2880
      TabIndex        =   310
      Top             =   9120
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel PLabel1 
      Height          =   690
      Index           =   58
      Left            =   0
      TabIndex        =   311
      Top             =   9840
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   "7 ¿î"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblBicGanji 
      Height          =   690
      Index           =   7
      Left            =   720
      TabIndex        =   312
      Top             =   9840
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
      FoColor         =   4210752
   End
   Begin PLABELLib.PLabel lblBicDong 
      Height          =   690
      Index           =   7
      Left            =   1440
      TabIndex        =   313
      Top             =   9840
      Width           =   855
      _Version        =   65536
      _ExtentX        =   1508
      _ExtentY        =   1217
      _StockProps     =   70
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   14737632
   End
   Begin PBUTTONLib.PButton lblOldR 
      Height          =   690
      Index           =   7
      Left            =   2880
      TabIndex        =   314
      Top             =   9840
      Width           =   735
      _Version        =   65536
      _ExtentX        =   1296
      _ExtentY        =   1217
      _StockProps     =   70
      Caption         =   " 0 - 11"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   12
         Charset         =   129
         Weight          =   400
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      MultiLine       =   -1  'True
   End
   Begin PLABELLib.PLabel lbl12sinsal 
      Height          =   345
      Index           =   0
      Left            =   4275
      TabIndex        =   315
      Top             =   1470
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "¿ª¸¶,Áö»ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lbl12sinsal 
      Height          =   345
      Index           =   1
      Left            =   4275
      TabIndex        =   316
      Top             =   2220
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "¿ª¸¶,Áö»ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lbl12sinsal 
      Height          =   345
      Index           =   2
      Left            =   4275
      TabIndex        =   317
      Top             =   2970
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "¿ª¸¶,Áö»ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lbl12sinsal 
      Height          =   345
      Index           =   3
      Left            =   4275
      TabIndex        =   318
      Top             =   3705
      Width           =   1095
      _Version        =   65536
      _ExtentX        =   1940
      _ExtentY        =   609
      _StockProps     =   70
      Caption         =   "¿ª¸¶,Áö»ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      BkColor         =   12640511
   End
   Begin PLABELLib.PLabel lblDate 
      Height          =   315
      Index           =   0
      Left            =   0
      TabIndex        =   319
      Top             =   360
      Width           =   3060
      _Version        =   65536
      _ExtentX        =   5397
      _ExtentY        =   556
      _StockProps     =   70
      Caption         =   "½Å »ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblDate 
      Height          =   315
      Index           =   1
      Left            =   3075
      TabIndex        =   320
      Top             =   360
      Width           =   3060
      _Version        =   65536
      _ExtentX        =   5397
      _ExtentY        =   556
      _StockProps     =   70
      Caption         =   "½Å »ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblDate 
      Height          =   315
      Index           =   2
      Left            =   6165
      TabIndex        =   321
      Top             =   360
      Width           =   3060
      _Version        =   65536
      _ExtentX        =   5397
      _ExtentY        =   556
      _StockProps     =   70
      Caption         =   "½Å »ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin PLABELLib.PLabel lblDate 
      Height          =   315
      Index           =   3
      Left            =   9240
      TabIndex        =   322
      Top             =   360
      Width           =   3060
      _Version        =   65536
      _ExtentX        =   5397
      _ExtentY        =   556
      _StockProps     =   70
      Caption         =   "½Å »ì"
      BeginProperty Font {0BE35203-8F91-11CE-9DE3-00AA004BB851} 
         Name            =   "±¼¸²"
         Size            =   8.26
         Charset         =   129
         Weight          =   700
         Underline       =   0   'False
         Italic          =   0   'False
         Strikethrough   =   0   'False
      EndProperty
      OutLine         =   -1  'True
      ModalFrame      =   -1  'True
      OutLineColor    =   16777215
      BkColor         =   4210752
      FoColor         =   16777215
   End
   Begin VB.Shape Shape1 
      Height          =   3435
      Index           =   0
      Left            =   45
      Top             =   690
      Width           =   12180
   End
End
Attribute VB_Name = "frmSaju"
Attribute VB_GlobalNameSpace = False
Attribute VB_Creatable = False
Attribute VB_PredeclaredId = True
Attribute VB_Exposed = False
Option Explicit
Public mBaseGan_Y As Integer
Public mBaseGan_M As Integer
Public mBaseGan_D As Integer
Public mBaseGan_T As Integer

Public mBaseJi_Y As Integer
Public mBaseJi_M As Integer
Public mBaseJi_D As Integer
Public mBaseJi_T As Integer

Public mBaseTime As Integer

Public mSex As Boolean

Public mBicDate As String
Public mSDate As String
Public mInDate As String
Public mOutDate As String

Private mUnDir As Boolean
Private mUnOld As Integer

Private mInOutDay As Long
Private mInOutHour As Long
Private mInOutTime As Long


Public Sub ShowData()
    Dim i, J As Integer
    Dim tN As Integer
    Dim curGan(4) As Integer
    Dim curJi(4) As Integer
    
    Dim sy, sm, sd, sh, smin As Integer
    Dim ey, em, ed, eh, emin As Integer
    Dim mDiffDay As Long
    Dim mDiffHour As Long
    Dim mDiffTime As Long
    Dim p As Integer
    Dim temp As String
    
    
    If mSex Then
        lblSex(0).BkColor = &HFF00FF: lblSex(1).BkColor = &H404040
    Else
        lblSex(0).BkColor = &H404040: lblSex(1).BkColor = &HFF00FF
    End If
            
    lblDate(0).Caption = mBicDate
    lblDate(1).Caption = mSDate
    lblDate(2).Caption = mInDate
    lblDate(3).Caption = mOutDate
    
    
    tN = GetSiJu(mBaseGan_D) + mBaseTime
    If tN > 9 Then
        mBaseGan_T = tN - 10
    Else: mBaseGan_T = tN
    End If
    
    mBaseJi_T = mBaseTime
    
    lblGan(0).Caption = gan(mBaseGan_Y) & " " & GetOH(mBaseGan_Y, True)
    lblGan(1).Caption = gan(mBaseGan_M) & " " & GetOH(mBaseGan_M, True)
    lblGan(2).Caption = gan(mBaseGan_D) & " " & GetOH(mBaseGan_D, True)
    lblGan(3).Caption = gan(mBaseGan_T) & " " & GetOH(mBaseGan_T, True)
    
    lblJi(0).Caption = ji(mBaseJi_Y) & " " & GetOH(mBaseJi_Y, False)
    lblJi(1).Caption = ji(mBaseJi_M) & " " & GetOH(mBaseJi_M, False)
    lblJi(2).Caption = ji(mBaseJi_D) & " " & GetOH(mBaseJi_D, False)
    lblJi(3).Caption = ji(mBaseJi_T) & " " & GetOH(mBaseJi_T, False)
    
    curGan(0) = mBaseGan_Y
    curGan(1) = mBaseGan_M
    curGan(2) = mBaseGan_D
    curGan(3) = mBaseGan_T
    
    curJi(0) = mBaseJi_Y
    curJi(1) = mBaseJi_M
    curJi(2) = mBaseJi_D
    curJi(3) = mBaseJi_T
    
    '³âÁÖ ¿ùÁÖ ¼øÇà
    mUnDir = UnDir(curGan(0), mSex)
    
    p = InStr(mBicDate, "³â")
    If p <> 0 Then
        temp = Mid(mBicDate, p - 4, 4)
        sy = Val(Mid(mBicDate, p - 4, 4))
    Else
        sy = 1974
    End If
    p = InStr(mBicDate, "¿ù")
    If p <> 0 Then
        temp = Mid(mBicDate, p - 2, 2)
        sm = Val(Mid(mBicDate, p - 2, 2))
    Else
        sm = 5
    End If
    p = InStr(mBicDate, "ÀÏ")
    If p <> 0 Then
       ' temp = Mid(mBicDate, p - 2, 2)
        sd = Val(Mid(mBicDate, p - 2, 2))
    Else
        sd = 26
    End If
    
    Select Case mBaseTime
        Case ÀÚ
            sh = 0: smin = 30
        Case Ãà
            sh = 2: smin = 30
        Case ÀÎ
            sh = 4: smin = 30
        Case ¹¦
            sh = 6: smin = 30
        Case Áø
            sh = 8: smin = 30
        Case »ç
            sh = 10: smin = 30
        Case ¿À
            sh = 12: smin = 30
        Case ¹Ì
            sh = 14: smin = 30
        Case ÁöÁö½Å
            sh = 16: smin = 30
        Case À¯
            sh = 18: smin = 30
        Case ¼ú
            sh = 20: smin = 30
        Case ÇØ
            sh = 22: smin = 30
    End Select
    
    
    If mUnDir Then
        lblUnDir(0).BkColor = &HFF00FF: lblUnDir(1).BkColor = &H404040
        p = InStr(mOutDate, "³â")
        If p <> 0 Then
            temp = Mid(mOutDate, p - 4, 4)
            ey = Val(Mid(mOutDate, p - 4, 4))
        Else
            ey = 1974
        End If
        p = InStr(mOutDate, "¿ù")
        If p <> 0 Then
            temp = Mid(mOutDate, p - 2, 2)
            em = Val(Mid(mOutDate, p - 2, 2))
        Else
            em = 5
        End If
        p = InStr(mOutDate, "ÀÏ")
        If p <> 0 Then
            temp = Mid(mOutDate, p - 2, 2)
            ed = Val(Mid(mOutDate, p - 2, 2))
        Else
            ed = 26
        End If
        p = InStr(mOutDate, "½Ã")
        If p <> 0 Then
            temp = Mid(mOutDate, p - 2, 2)
            eh = Val(Mid(mOutDate, p - 2, 2))
        Else
            eh = 1
        End If
        p = InStr(mOutDate, "ºÐ")
        If p <> 0 Then
            temp = Mid(mOutDate, p - 2, 2)
            emin = Val(Mid(mOutDate, p - 2, 2))
        Else
            emin = 30
        End If
    Else
        lblUnDir(0).BkColor = &H404040: lblUnDir(1).BkColor = &HFF00FF
        p = InStr(mInDate, "³â")
        If p <> 0 Then
            temp = Mid(mInDate, p - 4, 4)
            ey = Val(Mid(mInDate, p - 4, 4))
        Else
            ey = 1974
        End If
        p = InStr(mInDate, "¿ù")
        If p <> 0 Then
            temp = Mid(mInDate, p - 2, 2)
            em = Val(Mid(mInDate, p - 2, 2))
        Else
            em = 5
        End If
        p = InStr(mInDate, "ÀÏ")
        If p <> 0 Then
            temp = Mid(mInDate, p - 2, 2)
            ed = Val(Mid(mInDate, p - 2, 2))
        Else
            ed = 26
        End If
        p = InStr(mInDate, "½Ã")
        If p <> 0 Then
            temp = Mid(mInDate, p - 2, 2)
            eh = Val(Mid(mInDate, p - 2, 2))
        Else
            eh = 1
        End If
        p = InStr(mInDate, "ºÐ")
        If p <> 0 Then
            temp = Mid(mInDate, p - 2, 2)
            emin = Val(Mid(mInDate, p - 2, 2))
        Else
            emin = 30
        End If
    End If
        
    mDiffDay = Abs(disp2days(sy, sm, sd, ey, em, ed))
    
    mUnOld = mDiffDay / 3
    
    lblBicOld.Caption = mUnOld
    
    
    p = InStr(mInDate, "³â")
    If p <> 0 Then
        temp = Mid(mInDate, p - 4, 4)
        ey = Val(Mid(mInDate, p - 4, 4))
    Else
        ey = 1974
    End If
    p = InStr(mInDate, "¿ù")
    If p <> 0 Then
        temp = Mid(mInDate, p - 2, 2)
        em = Val(Mid(mInDate, p - 2, 2))
    Else
        em = 5
    End If
    p = InStr(mInDate, "ÀÏ")
    If p <> 0 Then
        temp = Mid(mInDate, p - 2, 2)
        ed = Val(Mid(mInDate, p - 2, 2))
    Else
        ed = 26
    End If
    p = InStr(mInDate, "½Ã")
    If p <> 0 Then
        temp = Mid(mInDate, p - 2, 2)
        eh = Val(Mid(mInDate, p - 2, 2))
    Else
        eh = 1
    End If
    p = InStr(mInDate, "ºÐ")
    If p <> 0 Then
        temp = Mid(mInDate, p - 2, 2)
        emin = Val(Mid(mInDate, p - 2, 2))
    Else
        emin = 30
    End If
    
    
    mDiffTime = Abs(getminbytime(ey, em, ed, eh, emin, sy, sm, sd, sh, smin))
    
    
    ' ÇÕÃæÆÄÇüÇØ ªO±â
    For i = 0 To 3
        Call ÇÕÃæÆÄÇüÇØ(curGan(i), i)
    Next i
    
    
    For i = 0 To 2
        For J = 1 + i To 3
         Call Set_ÇÕÃæÆÄÇüÇØ(curJi(i), curJi(J), i, J)
        Next J
    Next i
    
    
    ' 12½Å»ì ªO±â(³â,ÀÏÁöÁö ±âÁØ)
    ' 12¿î ªO±â(ÀÏ ÁöÁö ±âÁØ)
    For i = 0 To 3
        lbl12sinsal(i).Caption = Sinsal12(curJi(0), curJi(i))
        lbl12sinsal(i).Caption = lbl12sinsal(i).Caption & "," & Sinsal12(curJi(2), curJi(i))
        lbl12(i).Caption = Un12(curGan(2), curJi(i))
    Next i

    lblDongGan(0).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), curGan(0))
    lblDongGan(1).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), curGan(1))
    lblDongGan(3).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), curGan(3))
    
    Dim janganinfo As Integer
    Dim strGan(3) As String
    For i = 0 To 2
        lblyearD(i).Font.Bold = False
        lblyearD(i).BkColor = &HC0C0C0
        lblMonthD(i).Font.Bold = False
        lblMonthD(i).BkColor = &HC0C0C0
        lbldayD(i).Font.Bold = False
        lbldayD(i).BkColor = &HC0C0C0
        lblTimeD(i).Font.Bold = False
        lblTimeD(i).BkColor = &HC0C0C0
    Next
        
    janganinfo = jIJANGGAN(curJi(0), mDiffTime, strGan(0), strGan(1), strGan(2))
    lblyearD(0).Caption = strGan(0): lblyearD(1).Caption = strGan(1): lblyearD(2).Caption = strGan(2)
    lblyearD(janganinfo - 1).Font.Bold = True: lblyearD(janganinfo - 1).BkColor = &HFFC0C0
    lblDongJi(0).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), GetGanjiNo(strGan(janganinfo - 1)))
    lblw(janganinfo - 1).BkColor = &HFF00FF
     
    strGan(0) = "": strGan(1) = "": strGan(2) = ""
    janganinfo = jIJANGGAN(curJi(1), mDiffTime, strGan(0), strGan(1), strGan(2))
    lblMonthD(0).Caption = strGan(0): lblMonthD(1).Caption = strGan(1): lblMonthD(2).Caption = strGan(2)
    lblMonthD(janganinfo - 1).Font.Bold = True: lblMonthD(janganinfo - 1).BkColor = &HFFC0C0
    lblDongJi(1).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), GetGanjiNo(strGan(janganinfo - 1)))
    lblw(janganinfo - 1).BkColor = &HFF00FF
    
    strGan(0) = "": strGan(1) = "": strGan(2) = ""
    janganinfo = jIJANGGAN(curJi(2), mDiffTime, strGan(0), strGan(1), strGan(2))
    lbldayD(0).Caption = strGan(0): lbldayD(1).Caption = strGan(1): lbldayD(2).Caption = strGan(2)
    lbldayD(janganinfo - 1).Font.Bold = True: lbldayD(janganinfo - 1).BkColor = &HFFC0C0
    lblDongJi(2).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), GetGanjiNo(strGan(janganinfo - 1)))
    lblw(janganinfo - 1).BkColor = &HFF00FF
    
    strGan(0) = "": strGan(1) = "": strGan(2) = ""
    janganinfo = jIJANGGAN(curJi(3), mDiffTime, strGan(0), strGan(1), strGan(2))
    lblTimeD(0).Caption = strGan(0): lblTimeD(1).Caption = strGan(1): lblTimeD(2).Caption = strGan(2)
    lblTimeD(janganinfo - 1).Font.Bold = True: lblTimeD(janganinfo - 1).BkColor = &HFFC0C0
    lblDongJi(3).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), GetGanjiNo(strGan(janganinfo - 1)))
    lblw(janganinfo - 1).BkColor = &HFF00FF
    
    '°ø¸Á
    Call GongMang(curGan(2), curJi(2))
    lblGongMang.Caption = ji(gGongMang(0)) & "," & ji(gGongMang(1))
    '¾çÀÎ»ì
    lblYangIn.Caption = YangIn(curGan(2))
    '¿øÁø»ì
    lblWonJin.Caption = WonJin(curJi(0), mSex)
    '¸í±Ã
    lblMGoong.Caption = MuyngGoong(curJi(3), curJi(1))
    
    lblJoYoo.Caption = ""
    
    Dim oldCnt As Integer
    Dim iGan, igg, stOld, enOld As Integer
    
    oldCnt = mUnOld
    For i = lblsOld.LBound To lblsOld.UBound
        oldCnt = oldCnt + 1
        If oldCnt > 9 Then
            oldCnt = 0
        End If
        
        lblsOld(i).Caption = oldCnt & " ¼¼"
    Next i
    
    iGan = curGan(1): igg = curJi(1)
    stOld = 0: enOld = mUnOld
    For i = lblBicGanji.LBound To lblBicGanji.UBound
        If mUnDir Then
            If iGan > °è Then
                iGan = °©
            End If
            If igg > ÇØ Then
                igg = ÀÚ
            End If
        Else
            If iGan < °© Then
                iGan = °è
            End If
            If igg < ÀÚ Then
                igg = ÇØ
            End If
        End If
        lblBicGanji(i).Caption = gan(iGan) & ji(igg)
        If i <> 0 Then
            lblBicDong(i).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), iGan)
            lblBic12(i).Caption = Un12(curGan(2), igg)
            lblBic12sin(i).Caption = Sinsal12(curJi(2), igg)
        End If
        lblOldR(i).Caption = " " & stOld & " ~ " & enOld
        If mUnDir Then
            iGan = iGan + 1: igg = igg + 1
        Else
            iGan = iGan - 1: igg = igg - 1
        End If
        stOld = enOld + 1
        enOld = enOld + 10
    Next
    
    If mUnOld <> 0 Then
        iGan = curGan(0) - (10 - mUnOld)
        If iGan < 0 Then iGan = 10 + iGan
        igg = curJi(0) - (10 - mUnOld)
        If igg < 0 Then igg = 12 + igg
    Else
        iGan = curGan(0): igg = curJi(0)
    End If
    For i = lblYearUn.LBound To lblYearUn.UBound
        If iGan > °è Then iGan = °©
        If igg > ÇØ Then igg = ÀÚ
            
        lblYearUn(i).Caption = gan(iGan) & ji(igg)
        lblYearDong(i).Caption = ¿ùÀÇ½ÉÃµ_Ãµ°£(curGan(2), iGan)
        iGan = iGan + 1: igg = igg + 1
    Next
    
End Sub

Private Sub Set_ÇÕÃæÆÄÇüÇØ(ByVal jiji As Integer, ByVal sJiji As Integer, ByVal i As Integer, ByVal J As Integer)
Dim ÇÕ As Boolean
Dim Ãæ As Boolean
Dim ÆÄ As Boolean
Dim Çü As Boolean
Dim ÇØ_1 As Boolean

ÇÕ = False
Ãæ = False
ÆÄ = False
Çü = False
ÇØ_1 = False

Select Case (jiji)
       Case ÀÚ:
           If sJiji = Ãà Then ÇÕ = True
           If sJiji = ¹¦ Then Çü = True
           If sJiji = À¯ Then ÆÄ = True
           If sJiji = ¿À Then Ãæ = True
           If sJiji = ¹Ì Then ÇØ_1 = True
       Case Ãà:
           If sJiji = ÀÚ Then ÇÕ = True
           If sJiji = ¼ú Then Çü = True
           If sJiji = Áø Then ÆÄ = True
           If sJiji = ¹Ì Then Ãæ = True
           If sJiji = ¿À Then ÇØ_1 = True
       Case ÀÎ:
           If sJiji = ÇØ Then ÇÕ = True
           If sJiji = »ç Then Çü = True
           If sJiji = ÇØ Then ÆÄ = True
           If sJiji = ÁöÁö½Å Then Ãæ = True
           If sJiji = »ç Then ÇØ_1 = True
       Case ¹¦:
           If sJiji = ¼ú Then ÇÕ = True
           If sJiji = ÀÚ Then Çü = True
           If sJiji = ¿À Then ÆÄ = True
           If sJiji = À¯ Then Ãæ = True
           If sJiji = Áø Then ÇØ_1 = True
       Case Áø:
           If sJiji = À¯ Then ÇÕ = True
           If sJiji = Áø Then Çü = True
           If sJiji = Ãà Then ÆÄ = True
           If sJiji = ¼ú Then Ãæ = True
           If sJiji = ¹¦ Then ÇØ_1 = True
       Case »ç:
           If sJiji = ÁöÁö½Å Then ÇÕ = True
           If sJiji = ÀÎ Then Çü = True
           If sJiji = ÁöÁö½Å Then ÆÄ = True
           If sJiji = ÇØ Then Ãæ = True
           If sJiji = ÀÎ Then ÇØ_1 = True
       Case ¿À:
           If sJiji = ¹Ì Then ÇÕ = True
           If sJiji = ¿À Then Çü = True
           If sJiji = ¹¦ Then ÆÄ = True
           If sJiji = ÀÚ Then Ãæ = True
           If sJiji = Ãà Then ÇØ_1 = True
       Case ¹Ì:
           If sJiji = ¿À Then ÇÕ = True
           If sJiji = ¼ú Then Çü = True
           If sJiji = ¼ú Then ÆÄ = True
           If sJiji = Ãà Then Ãæ = True
           If sJiji = ÀÚ Then ÇØ_1 = True
       Case ÁöÁö½Å:
           If sJiji = »ç Then ÇÕ = True
           If sJiji = »ç Then Çü = True
           If sJiji = »ç Then ÆÄ = True
           If sJiji = ÀÎ Then Ãæ = True
           If sJiji = ÇØ Then ÇØ_1 = True
       Case À¯:
           If sJiji = Áø Then ÇÕ = True
           If sJiji = À¯ Then Çü = True
           If sJiji = ÀÚ Then ÆÄ = True
           If sJiji = ¹¦ Then Ãæ = True
           If sJiji = ¼ú Then ÇØ_1 = True
       Case ¼ú:
           If sJiji = ¹¦ Then ÇÕ = True
           If sJiji = ¹Ì Then Çü = True
           If sJiji = ¹Ì Then ÆÄ = True
           If sJiji = ÀÎ Then Ãæ = True
           If sJiji = À¯ Then ÇØ_1 = True
       Case ÇØ:
           If sJiji = ÀÎ Then ÇÕ = True
           If sJiji = ÇØ Then Çü = True
           If sJiji = ÀÎ Then ÆÄ = True
           If sJiji = »ç Then Ãæ = True
           If sJiji = ÁöÁö½Å Then ÇØ_1 = True
End Select


'³âÇÕ(0)Ãæ(1)ÆÄ(2)Çü(3)ÇØ(4)
If i = 0 Then
   If J = 1 Then
       If ÇÕ = True Then
          lblyearHCP(0).Font.Bold = True
          'lblyearHCP(0).FoColor = &HFF&
          lblyearHCP(0).BkColor = &HFFC0C0
          lblMonthHCP(0).Font.Bold = True
         ' lblMonthHCP(0).FoColor = &HFF&
          lblMonthHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblyearHCP(1).Font.Bold = True
         ' lblyearHCP(1).FoColor = &HFF&
          lblyearHCP(1).BkColor = &HFF00FF
          lblMonthHCP(1).Font.Bold = True
         ' lblMonthHCP(1).FoColor = &HFF&
          lblMonthHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblyearHCP(2).Font.Bold = True
         ' lblyearHCP(2).FoColor = &HFF&
          lblyearHCP(2).BkColor = &HFFC0FF
          lblMonthHCP(2).Font.Bold = True
         ' lblMonthHCP(2).FoColor = &HFF&
          lblMonthHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblyearHCP(3).Font.Bold = True
          'lblyearHCP(3).FoColor = &HFF&
          lblyearHCP(3).BkColor = &H80FF&
          lblMonthHCP(3).Font.Bold = True
        '  lblMonthHCP(3).FoColor = &HFF&
          lblMonthHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblyearHCP(4).Font.Bold = True
         ' lblyearHCP(4).FoColor = &HFF&
          lblyearHCP(4).BkColor = &HC0C0FF
          lblMonthHCP(4).Font.Bold = True
        '  lblMonthHCP(4).FoColor = &HFF&
          lblMonthHCP(4).BkColor = &HC0C0FF
       End If
   ElseIf J = 2 Then
       If ÇÕ = True Then
          lblyearHCP(0).Font.Bold = True
         ' lblyearHCP(0).FoColor = &HFF&
          lblyearHCP(0).BkColor = &HFFC0C0
          lblDayHCP(0).Font.Bold = True
         ' lblDayHCP(0).FoColor = &HFF&
          lblDayHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblyearHCP(1).Font.Bold = True
        '  lblyearHCP(1).FoColor = &HFF&
          lblyearHCP(1).BkColor = &HFF00FF
          lblDayHCP(1).Font.Bold = True
         ' lblDayHCP(1).FoColor = &HFF&
          lblDayHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblyearHCP(2).Font.Bold = True
        '  lblyearHCP(2).FoColor = &HFF&
          lblyearHCP(2).BkColor = &HFFC0FF
          lblDayHCP(2).Font.Bold = True
        '  lblDayHCP(2).FoColor = &HFF&
          lblDayHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblyearHCP(3).Font.Bold = True
         ' lblyearHCP(3).FoColor = &HFF&
          lblyearHCP(3).BkColor = &H80FF&
          lblDayHCP(3).Font.Bold = True
        '  lblDayHCP(3).FoColor = &HFF&
          lblDayHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblyearHCP(4).Font.Bold = True
          'lblyearHCP(4).FoColor = &HFF&
          lblyearHCP(4).BkColor = &HC0C0FF
          lblDayHCP(4).Font.Bold = True
         ' lblDayHCP(4).FoColor = &HFF&
          lblDayHCP(4).BkColor = &HC0C0FF
       End If
   ElseIf J = 3 Then
       If ÇÕ = True Then
          lblyearHCP(0).Font.Bold = True
        '  lblyearHCP(0).FoColor = &HFF&
          lblyearHCP(0).BkColor = &HFFC0C0
          lblTimeHCP(0).Font.Bold = True
         ' lblTimeHCP(0).FoColor = &HFF&
          lblTimeHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblyearHCP(1).Font.Bold = True
         ' lblyearHCP(1).FoColor = &HFF&
          lblyearHCP(1).BkColor = &HFF00FF
          lblTimeHCP(1).Font.Bold = True
          'lblTimeHCP(1).FoColor = &HFF&
          lblTimeHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblyearHCP(2).Font.Bold = True
         ' lblyearHCP(2).FoColor = &HFF&
          lblyearHCP(2).BkColor = &HFFC0FF
          lblTimeHCP(2).Font.Bold = True
          'lblTimeHCP(2).FoColor = &HFF&
          lblTimeHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblyearHCP(3).Font.Bold = True
         ' lblyearHCP(3).FoColor = &HFF&
          lblyearHCP(3).BkColor = &H80FF&
          lblTimeHCP(3).Font.Bold = True
         ' lblTimeHCP(3).FoColor = &HFF&
          lblTimeHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblyearHCP(4).Font.Bold = True
         ' lblyearHCP(4).FoColor = &HFF&
          lblyearHCP(4).BkColor = &HC0C0FF
          lblTimeHCP(4).Font.Bold = True
         ' lblTimeHCP(4).FoColor = &HFF&
          lblTimeHCP(4).BkColor = &HC0C0FF
       End If
   End If
ElseIf i = 1 Then
   If J = 2 Then
       If ÇÕ = True Then
          lblMonthHCP(0).Font.Bold = True
         ' lblMonthHCP(0).FoColor = &HFF&
          lblMonthHCP(0).BkColor = &HFFC0C0
          lblDayHCP(0).Font.Bold = True
         ' lblDayHCP(0).FoColor = &HFF&
          lblDayHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblMonthHCP(1).Font.Bold = True
         ' lblMonthHCP(1).FoColor = &HFF&
          lblMonthHCP(1).BkColor = &HFF00FF
          lblDayHCP(1).Font.Bold = True
         ' lblDayHCP(1).FoColor = &HFF&
          lblDayHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblMonthHCP(2).Font.Bold = True
         ' lblMonthHCP(2).FoColor = &HFF&
          lblMonthHCP(2).BkColor = &HFFC0FF
          lblDayHCP(2).Font.Bold = True
         ' lblDayHCP(2).FoColor = &HFF&
          lblDayHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblMonthHCP(3).Font.Bold = True
         ' lblMonthHCP(3).FoColor = &HFF&
          lblMonthHCP(3).BkColor = &H80FF&
          lblDayHCP(3).Font.Bold = True
         ' lblDayHCP(3).FoColor = &HFF&
          lblDayHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblMonthHCP(4).Font.Bold = True
         ' lblMonthHCP(4).FoColor = &HFF&
          lblMonthHCP(4).BkColor = &HC0C0FF
          lblDayHCP(4).Font.Bold = True
         ' lblDayHCP(4).FoColor = &HFF&
          lblDayHCP(4).BkColor = &HC0C0FF
       End If
   ElseIf J = 3 Then
       If ÇÕ = True Then
          lblMonthHCP(0).Font.Bold = True
         ' lblMonthHCP(0).FoColor = &HFF&
          lblMonthHCP(0).BkColor = &HFFC0C0
          lblTimeHCP(0).Font.Bold = True
         ' lblTimeHCP(0).FoColor = &HFF&
          lblTimeHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblMonthHCP(1).Font.Bold = True
         ' lblMonthHCP(1).FoColor = &HFF&
          lblMonthHCP(1).BkColor = &HFF00FF
          lblTimeHCP(1).Font.Bold = True
        '  lblTimeHCP(1).FoColor = &HFF&
          lblTimeHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblMonthHCP(2).Font.Bold = True
         ' lblMonthHCP(2).FoColor = &HFF&
          lblMonthHCP(2).BkColor = &HFFC0FF
          lblTimeHCP(2).Font.Bold = True
          'lblTimeHCP(2).FoColor = &HFF&
          lblTimeHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblMonthHCP(3).Font.Bold = True
         ' lblMonthHCP(3).FoColor = &HFF&
          lblMonthHCP(3).BkColor = &H80FF&
          lblTimeHCP(3).Font.Bold = True
         ' lblTimeHCP(3).FoColor = &HFF&
          lblTimeHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblMonthHCP(4).Font.Bold = True
         ' lblMonthHCP(4).FoColor = &HFF&
          lblMonthHCP(4).BkColor = &HC0C0FF
          lblTimeHCP(4).Font.Bold = True
         ' lblTimeHCP(4).FoColor = &HFF&
          lblTimeHCP(4).BkColor = &HC0C0FF
       End If
   End If
ElseIf i = 2 Then
   If J = 3 Then
       If ÇÕ = True Then
          lblDayHCP(0).Font.Bold = True
          'lblDayHCP(0).FoColor = &HFF&
          lblDayHCP(0).BkColor = &HFFC0C0
          lblTimeHCP(0).Font.Bold = True
         ' lblTimeHCP(0).FoColor = &HFF&
          lblTimeHCP(0).BkColor = &HFFC0C0
       End If
       If Ãæ = True Then
          lblDayHCP(1).Font.Bold = True
          'lblDayHCP(1).FoColor = &HFF&
          lblDayHCP(1).BkColor = &HFF00FF
          lblTimeHCP(1).Font.Bold = True
         ' lblTimeHCP(1).FoColor = &HFF&
          lblTimeHCP(1).BkColor = &HFF00FF
       End If
       If ÆÄ = True Then
          lblDayHCP(2).Font.Bold = True
         ' lblDayHCP(2).FoColor = &HFF&
          lblDayHCP(2).BkColor = &HFFC0FF
          lblTimeHCP(2).Font.Bold = True
          'lblTimeHCP(2).FoColor = &HFF&
          lblTimeHCP(2).BkColor = &HFFC0FF
       End If
       If Çü = True Then
          lblDayHCP(3).Font.Bold = True
         ' lblDayHCP(3).FoColor = &HFF&
          lblDayHCP(3).BkColor = &H80FF&
          lblTimeHCP(3).Font.Bold = True
         ' lblTimeHCP(3).FoColor = &HFF&
          lblTimeHCP(3).BkColor = &H80FF&
       End If
       If ÇØ_1 = True Then
          lblDayHCP(4).Font.Bold = True
         ' lblDayHCP(4).FoColor = &HFF&
          lblDayHCP(4).BkColor = &HC0C0FF
          lblTimeHCP(4).Font.Bold = True
         ' lblTimeHCP(4).FoColor = &HFF&
          lblTimeHCP(4).BkColor = &HC0C0FF
       End If
   End If
End If

End Sub
