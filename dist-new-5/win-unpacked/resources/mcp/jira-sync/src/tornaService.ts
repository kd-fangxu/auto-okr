import axios from 'axios'
import dotenv from 'dotenv'

// 加载环境变量
dotenv.config()

// 获取环境变量
const TORNA_API_URL = process.env.TORNA_API_URL || ''
const TORNA_TOKEN = process.env.TORNA_TOKEN || ''

// 创建 axios 实例
const client = axios.create({
  baseURL: TORNA_API_URL,
  headers: {
    'Content-Type': 'application/json',
    Authorization: TORNA_TOKEN,
    'Accept-Encoding': 'identity' // 禁用压缩以避免解压错误
  },
  timeout: 10000 // 10秒超时
})

// Api接口定义
interface Params {
  name: string
  type: string
  description: string
}
interface Api {
  data: {
    name: string
    url: string
    httpMethod: string
    requestParams: Params[]
    pathParams: Params[]
    responseParams: Params[]
  }
}

// 获取Api列表
export const getApi = async (id: string) => {
  try {
    const response = await client.get<Api>('', {
      params: {
        id
      }
    })
    const data = response?.data?.data ?? {}
    const { name, url, httpMethod, requestParams, pathParams, responseParams } =
      data
    return JSON.stringify(
      {
        name,
        url,
        httpMethod,
        requestParams: requestParams.map(param => ({
          name: param.name,
          type: param.type,
          description:
            param.description === 'No comments found.'
              ? undefined
              : param.description
        })),
        pathParams: pathParams.map(param => ({
          name: param.name,
          type: param.type,
          description:
            param.description === 'No comments found.'
              ? undefined
              : param.description
        })),
        responseParams: responseParams.map(param => ({
          name: param.name,
          type: param.type,
          description:
            param.description === 'No comments found.'
              ? undefined
              : param.description
        }))
      },
      null,
      2
    )
  } catch (error: any) {
    console.error('Error fetching api:', error)
    throw error
  }
}
