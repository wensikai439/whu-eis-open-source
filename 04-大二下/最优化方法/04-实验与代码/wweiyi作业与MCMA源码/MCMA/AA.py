import pandas as pd

# 读取Excel文件
file_path = "附件2：2024.1-8生产系统数据 4.14.xlsx"
xls = pd.ExcelFile(file_path)

# 分别读取各个子表
sales_df = pd.read_excel(file_path, sheet_name='销售收入')
vc_df = pd.read_excel(file_path, sheet_name='生产变动成本')
gc_df = pd.read_excel(file_path, sheet_name='生产公用成本')
labour_df = pd.read_excel(file_path, sheet_name='人工成本')
fee_s = pd.read_excel(file_path, sheet_name='销售费用')
fee_m = pd.read_excel(file_path, sheet_name='管理费用')
fee_f = pd.read_excel(file_path, sheet_name='财务费用')

# 提取有效销售数据（四型硅片）
sales_data = sales_df.iloc[1:5, [0, 1, 3, 4, 5]]
sales_data.columns = ["产品名称", "规格", "单价", "销量", "销售收入"]
sales_data["单价"] = pd.to_numeric(sales_data["单价"])
sales_data["销量"] = pd.to_numeric(sales_data["销量"])
sales_data["销售收入"] = pd.to_numeric(sales_data["销售收入"])
sales_data.reset_index(drop=True, inplace=True)

# 读取四型硅片的单位变动成本（来自成本表的第2行）
vc_unit_costs = [
    float(vc_df.iloc[1, 5]),   # 182硅片
    float(vc_df.iloc[1, 7]),   # 210*210硅片
    float(vc_df.iloc[1, 9]),   # 210*182硅片
    float(vc_df.iloc[1, 11])   # P型210硅片
]

# 计算生产变动成本（按“每万片成本 × 万片”计算）
vc_total = sum([vc_unit_costs[i] * (sales_data["销量"][i] / 10000) for i in range(4)])

# 硅泥收入（负向抵扣成本）
silicon_mud_revenue = float(vc_df.iloc[6, 5])
vc_total_final = vc_total - silicon_mud_revenue

# 提取其余费用项（取1月数据，索引1）
gc_total = pd.to_numeric(gc_df.iloc[1, 1], errors='coerce')  # 公用成本
labour_total = pd.to_numeric(labour_df.iloc[1, 1], errors='coerce')  # 人工
fee_s_total = pd.to_numeric(fee_s.iloc[1, 1], errors='coerce')  # 销售
fee_m_total = pd.to_numeric(fee_m.iloc[1, 1], errors='coerce')  # 管理
fee_f_total = pd.to_numeric(fee_f.iloc[1, 1], errors='coerce')  # 财务

# 计算总收入与总利润
total_revenue = sales_data["销售收入"].sum()
total_cost = vc_total_final + gc_total + labour_total + fee_s_total + fee_m_total + fee_f_total
profit = total_revenue - total_cost

# 打印利润模型结果
result = pd.DataFrame({
    "项目": ["总销售收入", "生产变动成本(扣除硅泥)", "生产公用成本", "人工成本", "销售费用", "管理费用", "财务费用", "总利润"],
    "金额(元)": [total_revenue, vc_total_final, gc_total, labour_total, fee_s_total, fee_m_total, fee_f_total, profit]
})
print(result)
