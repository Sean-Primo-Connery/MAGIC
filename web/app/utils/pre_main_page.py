import streamlit as st


def pre_main_page():
    """
    注入全局 CSS，调整页面布局
    """
    st.markdown(
        """
        <style>
        /* 0. 头部仍隐藏 */
        header[data-testid="stHeader"]{display:none;}

        /* 1. 自定义想要的留白尺寸（都能随手改） */
        :root{
            --gap-x: 20px;   /* 左右 */
            --gap-y: 0px;   /* 上下 */
        }

        /* 2. 只给主 block-container 加你想要的留白 */
        div[data-testid="stMainBlockContainer"].block-container{
            /* 上下左右各写一遍，确保盖过媒体查询 */
            padding-top:var(--gap-y)!important;
            padding-bottom:var(--gap-y)!important;
            padding-left:var(--gap-x)!important;
            padding-right:var(--gap-x)!important;

            margin:0!important;
            max-width:100%!important;
            width:100%!important;
        }

        /* 自身与内部 iframe 归零 */
        .st-key-vh_probe,
        .st-key-vh_probe > div,
        .st-key-vh_probe iframe{
          height:0 !important;
          min-height:0 !important;
          margin:0 !important;
          padding:0 !important;
          border:0 !important;
          overflow:hidden !important;
          line-height:0 !important;
        }

        </style>
        """,
        unsafe_allow_html=True
    )
